import pytest

from job_search_helper.ats import HTTPResponse
from sitemap_witness import BOARDS, verify
from urllib.parse import urlsplit


@pytest.mark.parametrize('company_id,division', [('COMP-0588', 'TheGoods'), ('COMP-0573', 'Comecer')])
def test_public_membership_detects_omitted_posting(company_id, division):
    name, board, _ = BOARDS[company_id]
    origin = 'https://' + urlsplit(board).netloc
    jobs = [dict(company_id=company_id, company=name, posting_id=str(1000 + index), title='Engineer',
                 description='Full duties', url=origin + path)
            for index, path in enumerate(('/job/Test/1000/', f'/{division}/job/Test/1001/'))]
    responses = {
        origin + '/sitemap.xml': '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + ''.join('<url><loc>' + j['url'] + '</loc></url>' for j in jobs) + '</urlset>',
        board: '<a class="jobTitle-link" href="' + jobs[0]['url'] + '">Engineer</a>',
        **{j['url']: '<link rel="canonical" href="' + j['url'] + '"><span itemprop="title">Engineer</span>'
           '<div itemprop="description">Full duties</div>' for j in jobs},
    }
    inventory = dict(status='complete', ats='SuccessFactors', source_url=board, jobs=jobs)
    reads = []

    def get(url):
        reads.append(url)
        return HTTPResponse(200, responses[url].encode())

    assert verify(company_id, inventory, get)['postings_verified'] == 2
    assert reads[0] == reads[-1] == origin + '/sitemap.xml'
    with pytest.raises(ValueError, match='omitted'):
        verify(company_id, dict(inventory, jobs=jobs[:1]), get)
    with pytest.raises(ValueError, match='description differs'):
        verify(company_id, dict(inventory, jobs=[dict(jobs[0], description='Short'), jobs[1]]), get)
