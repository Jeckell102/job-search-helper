"""Compare saved candidate output to independently fetched employer evidence."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

from job_search_helper.successfactors import ATS_CORPORATION_SOURCE, CROWN_SOURCE, _Page
from sheet_classic_provider import live_classic_reader
from sheet_tennant_provider import detail


# Path families from each employer's original operator qualification.
BOARDS = {
    'COMP-0573': ('ATS Corporation', ATS_CORPORATION_SOURCE, r'/(?:(?:PA|Comecer)/)?job/'),
    'COMP-0588': ('Crown Equipment', CROWN_SOURCE, r'/(?:(?:TheGoods|17West)/)?job/'),
}
NAMESPACE = '{http://www.sitemaps.org/schemas/sitemap/0.9}'


def membership(body, host, prefix):
    if len(body) > 2 * 1024 * 1024 or re.search(rb'<!\s*(?:DOCTYPE|ENTITY)', body, re.I):
        raise ValueError('Invalid sitemap document.')
    root = ElementTree.fromstring(body)
    if root.tag != NAMESPACE + 'urlset':
        raise ValueError('Expected a sitemap URL set.')
    jobs = {}
    for entry in root:
        locations = entry.findall(NAMESPACE + 'loc')
        if entry.tag != NAMESPACE + 'url' or len(locations) != 1 or not locations[0].text:
            raise ValueError('Malformed sitemap entry.')
        url = locations[0].text.strip()
        parts = urlsplit(url)
        if parts.scheme != 'https' or parts.netloc != host or parts.query or parts.fragment:
            raise ValueError('Sitemap entry crosses the approved board boundary.')
        if 'job' not in parts.path.split('/'):
            continue
        match = re.fullmatch(prefix + r'[^/]+/([0-9]{4,24})/', parts.path)
        if not match or match[1] in jobs or len(jobs) >= 2500:
            raise ValueError('Unexpected or repeated posting identity.')
        jobs[match[1]] = url
    if not jobs:
        raise ValueError('Expected a nonempty sitemap.')
    return jobs


def verify(company_id, inventory, read):
    name, board, prefix = BOARDS[company_id]
    if (inventory['status'] != 'complete' or inventory['ats'] != 'SuccessFactors'
            or inventory['source_url'] != board or inventory.get('outcome_failure')):
        raise ValueError('Candidate did not complete the requested employer board.')

    def fetch(url):
        response = read(url)
        if response.status != 200 or not isinstance(response.body, bytes):
            raise ValueError(f'Official employer evidence unavailable for {url}.')
        return response.body

    sitemap = urljoin(board, '/sitemap.xml')
    host = urlsplit(board).netloc
    expected = membership(fetch(sitemap), host, prefix)
    visible = {urljoin(board, href) for href, _ in _Page(fetch(board).decode()).links}
    if not visible or not visible.issubset(expected.values()):
        raise ValueError('Official sitemap did not cover the visible board.')
    rows = inventory['jobs']
    by_id = {str(job['posting_id']): job for job in rows}
    if len(by_id) != len(rows) or set(expected) != set(by_id):
        raise ValueError('Candidate omitted, added or repeated a posting.')
    receipts = []
    for ident, url in sorted(expected.items()):
        job = by_id[ident]
        if job['company_id'] != company_id or job['company'] != name or job['url'] != url:
            raise ValueError('Candidate changed a posting identity.')
        checksum = detail(fetch(url).decode(), job['title'], url)
        if checksum != sha256(job['description'].encode()).hexdigest():
            raise ValueError('Candidate description differs from the official detail.')
        receipts.append([ident, url, job['title'], checksum])
    if membership(fetch(sitemap), host, prefix) != expected:
        raise ValueError('Employer membership changed during verification.')
    return {'company_id': company_id, 'board': board, 'postings_verified': len(receipts),
            'cohort_sha256': sha256(json.dumps(receipts, ensure_ascii=False).encode()).hexdigest()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('company_id', choices=BOARDS)
    parser.add_argument('candidate_inventory', type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.company_id, json.loads(args.candidate_inventory.read_text()), live_classic_reader())))
