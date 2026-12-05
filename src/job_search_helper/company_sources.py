"""Verified company source repairs, guarded against later spreadsheet edits.

The spreadsheet remains authoritative: a repair applies only to the exact
company ID, name and stale/empty source that was investigated. A changed
source bypasses the repair. Public employer evidence is recorded with each
entry so this small company-specific registry can be audited and retired.
"""

REPAIRS = {'COMP-0440': {'ats': 'Cornerstone careers',
               'company': 'Ducommun',
               'evidence': 'Official Ducommun Cornerstone career site',
               'expected_url': 'https://www.ducommun.com/careers/CareersHome.aspx/',
               'expected_urls': ['https://www.ducommun.com/careers/CareersHome.aspx'],
               'url': 'https://www.ducommun.com/careers/CareersHome.aspx/'},
 'COMP-0279': {'ats': 'Greenhouse',
               'company': 'Tulip Interfaces',
               'evidence': 'https://tulip.co/careers/job-posting/?gh_jid=7493003003',
               'expected_url': 'https://tulip.co/careers/',
               'url': 'https://boards.greenhouse.io/tulip'},
 'COMP-0006': {'ats': 'Jibe',
               'company': 'V2X',
               'evidence': 'https://gov2x.com/careers/',
               'expected_url': 'https://gov2x.com/careers/',
               'url': 'https://careers.gov2x.com/jobs'},
 'COMP-0008': {'ats': 'KBR',
               'company': 'KBR',
               'evidence': 'https://careers.kbr.com/us/en',
               'expected_url': 'https://careers.kbr.com/us/en',
               'url': 'https://jobs.kbr.com/'},
 'COMP-0010': {'ats': 'Avature',
               'company': 'ManTech',
               'evidence': 'https://www.mantech.com/careers/why-mantech/',
               'expected_url': 'https://www.mantech.com/careers/why-mantech/',
               'url': 'https://careers.mantech.com/en_US/careers/'},
 'COMP-0016': {'ats': 'Workday (LinQuest scoped)',
               'company': 'LinQuest',
               'evidence': 'LinQuest careers route redirects applicants to the KBR Careers Workday board; scope is enforced by the explicit LinQuest query and employer metadata validation.',
               'expected_url': 'https://kbr.wd5.myworkdayjobs.com/en-US/KBR_Careers',
               'url': 'https://kbr.wd5.myworkdayjobs.com/en-US/KBR_Careers?q=LinQuest'},
 'COMP-0014': {'ats': 'Workable',
               'company': 'Sigma Defense',
               'evidence': 'https://sigmadefense.com/careers/',
               'expected_url': '',
               'url': 'https://apply.workable.com/sigmadefense/'},
 'COMP-0017': {'ats': 'Eightfold',
               'company': 'Modern Technology Solutions, Inc. (MTSI)',
               'evidence': 'https://talent.mtsi-va.com/careers?pid=1133913869838&sort_by=hot&start=0',
               'expected_url': 'https://talent.mtsi-va.com/careers?pid=1133913869838&sort_by=hot&start=0',
               'expected_urls': ['https://careers.mtsi-va.com/',
                                 'https://www.mtsi-va.com/careers'],
               'url': 'https://talent.mtsi-va.com/careers'},
 'COMP-0027': {'ats': 'Greenhouse',
               'company': 'Two Six Technologies',
               'evidence': 'https://twosixtech.com/careers/current-opportunities/',
               'expected_url': '',
               'expected_urls': ['https://twosixtech.com/careers/current-opportunities/'],
               'url': 'https://job-boards.greenhouse.io/twosixtechnologies'},
 'COMP-0029': {'ats': 'Jobvite',
               'company': 'SRC, Inc.',
               'evidence': 'Official SRC Jobvite careers board',
               'expected_url': 'https://jobs.jobvite.com/src-inc/search?c=&l=&q=',
               'url': 'https://jobs.jobvite.com/src-inc/jobs'},
 'COMP-0030': {'ats': 'Paylocity',
               'company': 'Toyon Research Corporation',
               'evidence': 'https://recruiting.paylocity.com/recruiting/jobs/All/bd41550a-6e7b-4b7e-a126-f71f29045093/Toyon-Research-Corporation',
               'expected_url': '',
               'url': 'https://recruiting.paylocity.com/recruiting/jobs/All/bd41550a-6e7b-4b7e-a126-f71f29045093/Toyon-Research-Corporation'},
 'COMP-0031': {'ats': 'Greenhouse',
               'company': 'Charles River Analytics',
               'evidence': 'https://cra.com/job-listings/',
               'expected_url': 'https://cra.com/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/charlesriveranalytics90/jobs?content=true'},
 'COMP-0036': {'ats': 'ADP',
               'company': 'Quantum Research International',
               'evidence': 'Official Quantum Research International ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=9201677718185_2&cid=594ac333-2670-4b2a-8586-5161ae72ff02&lang=en_US&type=JS',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=594ac333-2670-4b2a-8586-5161ae72ff02&ccId=9201677718185_2&lang=en_US'},
 'COMP-0044': {'ats': 'ADP',
               'company': 'Trident Systems',
               'evidence': 'Official Trident Systems ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=3825f7a8-dec1-43e7-a9d0-eaac67e830d1&lang=en_US&type=JS',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=3825f7a8-dec1-43e7-a9d0-eaac67e830d1&ccId=19000101_000001&lang=en_US'},
 'COMP-0046': {'ats': 'Jibe',
               'company': 'Akima',
               'evidence': 'https://www.akima.com/careers/',
               'expected_url': 'https://www.akima.com/careers/',
               'url': 'https://careers.akima.com/jobs'},
 'COMP-0057': {'ats': 'Greenhouse',
               'company': 'Castelion',
               'evidence': 'https://www.castelion.com/careers/',
               'expected_url': 'https://www.castelion.com/careers/',
               'url': 'https://boards.greenhouse.io/castelioncorporation'},
 'COMP-0066': {'ats': 'Rippling',
               'company': 'Forterra',
               'evidence': 'https://www.forterra.com/careers',
               'expected_url': 'https://www.forterra.com/careers',
               'url': 'https://ats.rippling.com/forterra/jobs'},
 'COMP-0067': {'ats': 'Greenhouse',
               'company': 'Saildrone',
               'evidence': 'https://www.saildrone.com/careers/available-jobs',
               'expected_url': 'https://www.saildrone.com/careers/available-jobs',
               'url': 'https://boards-api.greenhouse.io/v1/boards/saildroneinc/jobs?content=true'},
 'COMP-0071': {'ats': 'BrassRing',
               'company': 'General Atomics',
               'evidence': 'https://www.ga.com/careers/',
               'expected_url': 'https://www.ga.com/careers/',
               'url': 'https://sjobs.brassring.com/TGNewUI/Search/Home/Home?partnerid=25539&siteid=5310'},
 'COMP-0081': {'ats': 'SuccessFactors',
               'company': 'Leonardo DRS',
               'evidence': 'https://www.leonardodrs.com/careers/',
               'expected_url': 'https://www.leonardodrs.com/careers/',
               'url': 'https://careers.leonardodrs.com/go/All-Jobs/8131200/'},
 'COMP-0089': {'ats': 'Dayforce',
               'company': 'Elbit Systems of America',
               'evidence': 'https://www.elbitsystems-us.com',
               'expected_url': 'https://jobs.dayforcehcm.com/en-US/esa/ESACAREERSITE/jobs/7933',
               'url': 'https://jobs.dayforcehcm.com/en-US/esa/ESACAREERSITE/jobs'},
 'COMP-0100': {'ats': 'Greenhouse',
               'company': 'Ursa Major',
               'evidence': 'https://ursamajor.com/careers/',
               'expected_url': 'https://ursamajor.com/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/ursamajor/jobs?content=true'},
 'COMP-0101': {'ats': 'Lever',
               'company': 'Hermeus',
               'evidence': 'https://www.hermeus.com/careers',
               'expected_url': 'https://www.hermeus.com/careers',
               'url': 'https://api.lever.co/v0/postings/hermeus'},
 'COMP-0103': {'ats': 'Greenhouse',
               'company': 'Astranis',
               'evidence': 'Official Astranis Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/astranis',
               'url': 'https://boards-api.greenhouse.io/v1/boards/astranis/jobs?content=true'},
 'COMP-0104': {'ats': 'Paycor Recruiting',
               'company': 'York Space Systems',
               'evidence': 'https://www.yorkspacesystems.com',
               'expected_url': '',
               'url': 'https://recruitingbypaycor.com/career/iframe.action?clientId=8a7883d0821e1a6301823c22a8bd068b'},
 'COMP-0105': {'ats': 'Greenhouse',
               'company': 'Rocket Lab',
               'evidence': 'https://rocketlabcorp.com/careers/',
               'expected_url': 'https://rocketlabcorp.com/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/rocketlab/jobs?content=true'},
 'COMP-0106': {'ats': 'Greenhouse',
               'company': 'TrellisWare Technologies',
               'evidence': 'Official TrellisWare Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/trelliswaretechnologies',
               'url': 'https://boards-api.greenhouse.io/v1/boards/trelliswaretechnologies/jobs?content=true'},
 'COMP-0111': {'ats': 'ADP',
               'company': 'Oceus',
               'evidence': 'https://www.oceus.io',
               'expected_url': 'https://oceus.io/careers/job-openings/',
               'expected_urls': ['https://oceus.io/careers/', 'https://oceus.io/careers',
                                 'https://oceusnetworks.applicantpro.com/jobs/'],
               'url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?cid=f20973e4-0a26-4401-9a89-13381fc2c79d&ccId=9200720139760_2&lang=en_US'},
 'COMP-0112': {'ats': 'BambooHR',
               'company': 'REDCOM Laboratories',
               'evidence': 'https://www.redcom.com/careers/',
               'expected_url': 'https://www.redcom.com/careers/',
               'url': 'https://redcom.bamboohr.com/careers'},
 'COMP-0115': {'ats': 'Jibe',
               'company': 'Viasat',
               'evidence': 'https://www.viasat.com',
               'expected_url': '',
               'url': 'https://careers.viasat.com/jobs'},
 'COMP-0119': {'ats': 'Jibe',
               'company': 'EchoStar',
               'evidence': 'https://www.echostar.com/careers',
               'expected_url': 'https://www.echostar.com/careers',
               'url': 'https://jobs.echostar.com/jobs'},
 'COMP-0120': {'ats': 'SuccessFactors',
               'company': 'SES',
               'evidence': 'https://careers.ses.com/search/',
               'expected_url': 'https://www.ses.com/company/careers',
               'url': 'https://careers.ses.com/search/?createNewAlert=false&q=&locationsearch=&optionsFacetsDD_customfield3=&optionsFacetsDD_customfield5='},
 'COMP-0122': {'ats': 'Jobvite',
               'company': 'Kymeta',
               'evidence': 'Official Kymeta Jobvite careers board',
               'expected_url': 'https://jobs.jobvite.com/kymetacorp',
               'url': 'https://jobs.jobvite.com/kymetacorp/jobs'},
 'COMP-0124': {'ats': 'iCIMS',
               'company': 'ST Engineering iDirect',
               'evidence': 'Official ST Engineering iDirect iCIMS careers board',
               'expected_url': 'https://careers-idirect.icims.com/jobs/intro?hashed=-626008887',
               'url': 'https://careers-idirect.icims.com/jobs/search'},
 'COMP-0133': {'ats': 'Phenom',
               'company': 'Juniper Networks',
               'evidence': 'https://careers.hpe.com/juniper',
               'expected_url': 'https://careers.hpe.com/juniper',
               'url': 'https://careers.hpe.com/juniper'},
 'COMP-0135': {'ats': 'Oracle Fusion',
               'company': 'Nokia',
               'evidence': 'https://jobs.nokia.com/en/sites/CX_1',
               'expected_url': 'https://www.nokia.com/careers/',
               'url': 'https://fa-evmr-saasfaprod1.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1'},
 'COMP-0138': {'ats': 'ADP',
               'company': 'Aviat Networks',
               'evidence': 'Official Aviat Networks ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=0ec0c5a4-f3ba-4be4-be2b-5d725d77f8ed&lang=en_US',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=0ec0c5a4-f3ba-4be4-be2b-5d725d77f8ed&ccId=19000101_000001&lang=en_US'},
 'COMP-0139': {'ats': 'Comeet',
               'company': 'Ceragon Networks',
               'evidence': 'https://www.ceragon.com/about-ceragon/careers',
               'expected_url': '',
               'url': 'https://www.comeet.com/jobs/ceragon/D3.003'},
 'COMP-0143': {'ats': 'Dayforce',
               'company': 'MultiTech',
               'evidence': 'https://www.multitech.com',
               'expected_url': '',
               'url': 'https://jobs.dayforcehcm.com/multitech/CANDIDATEPORTAL'},
 'COMP-0146': {'ats': 'SuccessFactors',
               'company': 'Belden',
               'evidence': 'https://careers.belden.com/search/?q=',
               'expected_url': 'https://careers.belden.com/',
               'url': 'https://careers.belden.com/search/?q='},
 'COMP-0148': {'ats': 'Greenhouse',
               'company': 'Phoenix Contact',
               'evidence': 'Official Phoenix Contact Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/phoenixcontact',
               'url': 'https://boards-api.greenhouse.io/v1/boards/phoenixcontact/jobs?content=true'},
 'COMP-0160': {'ats': 'Greenhouse',
               'company': 'Echodyne',
               'evidence': 'Official Echodyne careers page',
               'expected_url': 'https://www.echodyne.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/echodynecorp/jobs?content=true'},
 'COMP-0161': {'ats': 'ADP',
               'company': 'Hidden Level',
               'evidence': 'Official Hidden Level ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=cbabd1ae-568b-4f70-933b-3f462f76c1b5&lang=en_US&selectedMenuKey=CurrentOpenings',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=cbabd1ae-568b-4f70-933b-3f462f76c1b5&ccId=19000101_000001&lang=en_US'},
 'COMP-0162': {'ats': 'Greenhouse',
               'company': 'CHAOS Industries',
               'evidence': 'https://www.chaosinc.com',
               'expected_url': '',
               'url': 'https://job-boards.greenhouse.io/chaosindustries'},
 'COMP-0163': {'ats': 'Greenhouse',
               'company': 'Epirus',
               'evidence': 'Official Epirus careers page',
               'expected_url': 'https://www.epirusinc.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/epirus/jobs?content=true'},
 'COMP-0164': {'ats': 'Ashby',
               'company': 'Allen Control Systems',
               'evidence': 'https://www.allencontrolsystems.com/company embeds the exact Ashby tenant.',
               'expected_url': 'https://job-boards.greenhouse.io/allencontrolsystems',
               'expected_urls': ['https://allencontrolsystems.com'],
               'url': 'https://jobs.ashbyhq.com/allen-control-systems'},
 'COMP-0165': {'ats': 'Paycor Recruiting',
               'company': 'DZYNE Technologies',
               'evidence': 'https://dzyne.com/careers/',
               'expected_url': 'https://dzyne.com/careers/',
               'url': 'https://recruitingbypaycor.com/career/iframe.action?clientId=8a7883d0843a56f5018444553020079d'},
 'COMP-0168': {'ats': 'Greenhouse',
               'company': 'DroneShield',
               'evidence': 'https://www.droneshield.com/careers',
               'expected_url': 'https://www.droneshield.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/droneshield/jobs?content=true'},
 'COMP-0170': {'ats': 'Ashby',
               'company': 'BRINC Drones',
               'evidence': 'Official BRINC Drones Ashby careers board',
               'expected_url': 'https://jobs.ashbyhq.com/brinc',
               'url': 'https://api.ashbyhq.com/posting-api/job-board/brinc?includeCompensation=true'},
 'COMP-0179': {'ats': 'Greenhouse',
               'company': 'Neros Technologies',
               'evidence': 'Official Neros Technologies Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/nerostechnologies',
               'url': 'https://boards-api.greenhouse.io/v1/boards/nerostechnologies/jobs?content=true'},
 'COMP-0189': {'ats': 'Greenhouse',
               'company': 'Zipline',
               'evidence': 'https://www.zipline.com/careers',
               'expected_url': 'https://www.zipline.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/flyzipline/jobs?content=true'},
 'COMP-0190': {'ats': 'Greenhouse',
               'company': 'Wing',
               'evidence': 'https://wing.com/careers',
               'expected_url': 'https://wing.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/wing/jobs?content=true'},
 'COMP-0198': {'ats': 'Greenhouse',
               'company': 'Agility Robotics',
               'evidence': 'https://www.agilityrobotics.com/careers',
               'expected_url': 'https://www.agilityrobotics.com/careers',
               'url': 'https://boards.greenhouse.io/agilityrobotics'},
 'COMP-0199': {'ats': 'Greenhouse',
               'company': 'Apptronik',
               'evidence': 'Official Apptronik Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/apptronik',
               'url': 'https://boards-api.greenhouse.io/v1/boards/apptronik/jobs?content=true'},
 'COMP-0201': {'ats': 'Greenhouse',
               'company': 'Locus Robotics',
               'evidence': 'https://locusrobotics.com/company/careers',
               'expected_url': 'https://locusrobotics.com/company/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/locusrobotics/jobs?content=true'},
 'COMP-0204': {'ats': 'Workable',
               'company': 'Exotec',
               'evidence': 'https://www.exotec.com/careers/',
               'expected_url': 'https://www.exotec.com/careers/',
               'url': 'https://apply.workable.com/exotec/'},
 'COMP-0207': {'ats': 'Lever',
               'company': 'Ambi Robotics',
               'evidence': 'https://www.ambirobotics.com/careers/',
               'expected_url': 'https://www.ambirobotics.com/careers/',
               'url': 'https://api.lever.co/v0/postings/ambirobotics'},
 'COMP-0209': {'ats': 'Greenhouse',
               'company': 'Formic',
               'evidence': 'https://formic.co/careers',
               'expected_url': 'https://formic.co/careers',
               'url': 'https://boards.greenhouse.io/formic'},
 'COMP-0210': {'ats': 'Greenhouse',
               'company': 'Path Robotics',
               'evidence': 'https://www.path-robotics.com/careers',
               'expected_url': 'https://www.path-robotics.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/pathrobotics/jobs?content=true'},
 'COMP-0212': {'ats': 'Lever',
               'company': 'Machina Labs',
               'evidence': 'https://machinalabs.ai/careers',
               'expected_url': 'https://machinalabs.ai/careers',
               'url': 'https://api.lever.co/v0/postings/MachinaLabs'},
 'COMP-0213': {'ats': 'Workable',
               'company': 'Realtime Robotics',
               'evidence': 'https://rtr.ai/open-positions/',
               'expected_url': 'https://rtr.ai/careers/',
               'url': 'https://apply.workable.com/realtime-robotics/'},
 'COMP-0215': {'ats': 'Lever',
               'company': 'ANYbotics',
               'evidence': 'https://www.anybotics.com/about-us/careers/',
               'expected_url': 'https://www.anybotics.com/about-us/careers/',
               'url': 'https://api.lever.co/v0/postings/anybotics'},
 'COMP-0217': {'ats': 'Lever',
               'company': 'Field AI',
               'evidence': 'https://www.fieldai.com/careers',
               'expected_url': 'https://www.fieldai.com/careers',
               'url': 'https://api.lever.co/v0/postings/field-ai'},
 'COMP-0218': {'ats': 'Greenhouse',
               'company': 'Outrider',
               'evidence': 'Official Outrider Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/outrider',
               'url': 'https://boards-api.greenhouse.io/v1/boards/outrider/jobs?content=true'},
 'COMP-0219': {'ats': 'Ashby',
               'company': 'Aurora Innovation',
               'evidence': 'https://aurora.tech/careers',
               'expected_url': 'https://aurora.tech/careers',
               'url': 'https://api.ashbyhq.com/posting-api/job-board/aurora-operations-inc?includeCompensation=true'},
 'COMP-0220': {'ats': 'Greenhouse',
               'company': 'Kodiak AI',
               'evidence': 'https://kodiak.ai/careers',
               'expected_url': 'https://kodiak.ai/careers',
               'url': 'https://boards.greenhouse.io/kodiak'},
 'COMP-0222': {'ats': 'Greenhouse',
               'company': 'Torc Robotics',
               'evidence': 'Official Torc Robotics Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/torcrobotics',
               'url': 'https://boards-api.greenhouse.io/v1/boards/torcrobotics/jobs?content=true'},
 'COMP-0224': {'ats': 'Lever',
               'company': 'PlusAI',
               'evidence': 'https://www.plus.ai/careers/',
               'expected_url': 'https://www.plus.ai/careers',
               'url': 'https://api.lever.co/v0/postings/plus-2'},
 'COMP-0225': {'ats': 'Greenhouse',
               'company': 'May Mobility',
               'evidence': 'Official May Mobility Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/maymobility',
               'url': 'https://boards-api.greenhouse.io/v1/boards/maymobility/jobs?content=true'},
 'COMP-0230': {'ats': 'Greenhouse',
               'company': 'Pronto',
               'evidence': 'https://job-boards.greenhouse.io/pronto',
               'expected_url': 'https://www.pronto.ai/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/pronto/jobs?content=true'},
 'COMP-0232': {'ats': 'Ashby',
               'company': 'Bedrock Robotics',
               'evidence': 'https://bedrockrobotics.com/careers',
               'expected_url': 'https://bedrockrobotics.com/careers',
               'url': 'https://jobs.ashbyhq.com/bedrock-robotics'},
 'COMP-0233': {'ats': 'BreezyHR',
               'company': 'Sabanto',
               'evidence': 'https://sabantoag.com/careers/',
               'expected_url': 'https://sabantoag.com/careers/',
               'url': 'https://sabanto.breezy.hr/'},
 'COMP-0234': {'ats': 'Ashby',
               'company': 'Carbon Robotics',
               'evidence': 'Official Carbon Robotics job-openings page embeds the employer-scoped Ashby board carbon-robotics.',
               'expected_url': 'https://carbonrobotics.com/careers',
               'expected_urls': ['https://carbonrobotics.com/careers', 'https://carbonrobotics.com/job-openings', 'https://www.carbonrobotics.com/job-openings'],
               'url': 'https://api.ashbyhq.com/posting-api/job-board/carbon-robotics'},
 'COMP-0252': {'ats': 'BambooHR',
               'company': 'Swift Navigation',
               'evidence': 'https://www.swiftnav.com/join-us',
               'expected_url': 'https://www.swiftnav.com/join-us',
               'url': 'https://swiftnav.bamboohr.com/careers'},
 'COMP-0264': {'ats': 'ADP',
               'company': 'Kearfott Corporation',
               'evidence': 'https://www.kearfott.com/careers/',
               'expected_url': 'https://www.kearfott.com/careers/',
               'url': 'https://myjobs.adp.com/kearfott'},
 'COMP-0267': {'ats': 'Lever',
               'company': 'Aeva',
               'evidence': 'https://www.aeva.com/careers/',
               'expected_url': 'https://www.aeva.com/careers/',
               'url': 'https://api.lever.co/v0/postings/aeva'},
 'COMP-0268': {'ats': 'Comeet',
               'company': 'Arbe Robotics',
               'evidence': 'https://arberobotics.com/career/',
               'expected_url': 'https://arberobotics.com/career/',
               'url': 'https://www.comeet.com/jobs/arbe/C6.001'},
 'COMP-0273': {'ats': 'Greenhouse',
               'company': 'Samsara',
               'evidence': 'https://www.samsara.com/company/careers',
               'expected_url': 'https://www.samsara.com/company/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/samsara/jobs?content=true'},
 'COMP-0280': {'ats': 'Ashby',
               'company': 'HiveMQ',
               'evidence': 'https://www.hivemq.com/company/careers/',
               'expected_url': 'https://www.hivemq.com/company/careers/',
               'url': 'https://jobs.ashbyhq.com/hivemq'},
 'COMP-0284': {'ats': 'Workable',
               'company': 'OnLogic',
               'evidence': 'https://www.onlogic.com',
               'expected_url': '',
               'url': 'https://apply.workable.com/onlogic-inc/'},
 'COMP-0288': {'ats': 'Rippling',
               'company': 'ADLINK Technology',
               'evidence': 'https://www.adlinktech.com',
               'expected_url': '',
               'url': 'https://ats.rippling.com/ampro-adlink-technology-inc/jobs'},
 'COMP-0290': {'ats': 'Greenhouse',
               'company': 'Axon',
               'evidence': 'https://www.axon.com/careers',
               'expected_url': 'https://www.axon.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/axon/jobs?content=true'},
 'COMP-0291': {'ats': 'Ashby',
               'company': 'Flock Safety',
               'evidence': 'https://www.flocksafety.com/careers',
               'expected_url': 'https://www.flocksafety.com/careers',
               'url': 'https://jobs.ashbyhq.com/Flock%20Safety'},
 'COMP-0292': {'ats': 'Greenhouse',
               'company': 'RapidSOS',
               'evidence': 'Official RapidSOS Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/rapidsos',
               'url': 'https://boards-api.greenhouse.io/v1/boards/rapidsos/jobs?content=true'},
 'COMP-0294': {'ats': 'Greenhouse',
               'company': 'Peregrine Technologies',
               'evidence': 'Official Peregrine Technologies Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/peregrinetechnologies',
               'url': 'https://boards-api.greenhouse.io/v1/boards/peregrinetechnologies/jobs?content=true'},
 'COMP-0299': {'ats': 'ADP',
               'company': 'Zetron',
               'evidence': 'Official Zetron ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=4d6b1e91-0479-436b-9d17-57172ef08654&lang=en_US&type=MP',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=4d6b1e91-0479-436b-9d17-57172ef08654&ccId=19000101_000001&lang=en_US'},
 'COMP-0309': {'ats': 'ADP',
               'company': 'Fairwinds Technologies',
               'evidence': 'Official Fairwinds Technologies ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=1b9312ef-f8ad-43d2-926b-12997288c359&lang=en_US&type=JS',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=1b9312ef-f8ad-43d2-926b-12997288c359&ccId=19000101_000001&lang=en_US'},
 'COMP-0313': {'ats': 'Jibe',
               'company': 'Trace Systems',
               'evidence': 'https://www.tracesystems.com/why-trace/',
               'expected_url': 'https://www.tracesystems.com/why-trace/',
               'url': 'https://careers.tracesystems.com/jobs'},
 'COMP-0314': {'ats': 'Jibe',
               'company': 'Intelligent Waves',
               'evidence': 'https://www.intelligentwaves.com/',
               'expected_url': '',
               'url': 'https://careers.intelligentwaves.com/jobs'},
 'COMP-0319': {'ats': 'Greenhouse',
               'company': 'AEVEX Aerospace',
               'evidence': 'Official AEVEX Aerospace Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/aevexaerospace',
               'url': 'https://boards-api.greenhouse.io/v1/boards/aevexaerospace/jobs?content=true'},
 'COMP-0326': {'ats': 'Ashby',
               'company': 'Corvus Robotics',
               'evidence': 'https://www.corvus-robotics.com/careers',
               'expected_url': 'https://www.corvus-robotics.com/careers',
               'url': 'https://jobs.ashbyhq.com/corvus-robotics'},
 'COMP-0327': {'ats': 'Ashby',
               'company': 'RobCo',
               'evidence': 'https://www.rob.co/en-us/careers',
               'expected_url': 'https://www.rob.co/en-us/careers',
               'url': 'https://api.ashbyhq.com/posting-api/job-board/robco?includeCompensation=true'},
 'COMP-0331': {'ats': 'JazzHR',
               'company': 'MAK Technologies',
               'evidence': 'Official MAK Technologies careers page links the employer-scoped MAK JazzHR board.',
               'expected_url': 'https://www.mak.com/connect/careers',
               'url': 'https://mak.applytojob.com/apply'},
 'COMP-0332': {'ats': 'BambooHR',
               'company': 'OneArc',
               'evidence': 'https://onearc.com/company/careers/',
               'expected_url': 'https://onearc.com/company/careers/',
               'url': 'https://onearc.bamboohr.com/careers'},
 'COMP-0334': {'ats': 'Workday',
               'company': 'CAE USA',
               'evidence': 'https://www.cae.com/cae-usa/careers-at-cae-usa',
               'expected_url': '',
               'url': 'https://cae.wd3.myworkdayjobs.com/en-US/career?Location_Country=bc33aa3152ec42d4995f4791a106ed09'},
 'COMP-0341': {'ats': 'ADP',
               'company': 'Engineering & Computer Simulations (ECS)',
               'evidence': 'Official ECS ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=340bcf7f-6e2a-408c-8463-00c0e70177ce&lang=en_US',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=340bcf7f-6e2a-408c-8463-00c0e70177ce&ccId=19000101_000001&lang=en_US'},
 'COMP-0345': {'ats': 'JazzHR',
               'company': 'Sea Machines Robotics',
               'evidence': 'https://sea-machines.com/careers/',
               'expected_url': 'https://sea-machines.com/careers/',
               'url': 'https://seamachines.applytojob.com/apply'},
 'COMP-0346': {'ats': 'WordPress careers',
               'company': 'Greensea IQ',
               'evidence': 'https://greenseaiq.com/careers/',
               'expected_url': 'https://greenseaiq.com/careers/',
               'url': 'https://greenseaiq.com/careers/'},
 'COMP-0349': {'ats': 'Rippling',
               'company': 'Blue Robotics',
               'evidence': 'https://bluerobotics.com/',
               'expected_url': '',
               'url': 'https://ats.rippling.com/blue-robotics/jobs'},
 'COMP-0351': {'ats': 'WordPress careers',
               'company': 'SeaRobotics',
               'evidence': 'https://searobotics.com/careers/',
               'expected_url': 'https://searobotics.com/careers/',
               'url': 'https://searobotics.com/careers/'},
 'COMP-0352': {'ats': 'Static careers page',
               'company': 'MARTAC',
               'evidence': 'https://martacsystems.com/careers/',
               'expected_url': 'https://martacsystems.com/careers/',
               'url': 'https://martacsystems.com/careers/'},
 'COMP-0353': {'ats': 'Workable',
               'company': 'Ocean Infinity',
               'evidence': 'Official Ocean Infinity Workable careers board',
               'expected_url': 'https://apply.workable.com/ocean-infinity/?lng=en',
               'url': 'https://apply.workable.com/ocean-infinity/'},
 'COMP-0355': {'ats': 'WordPress careers',
               'company': 'Jaia Robotics',
               'evidence': 'https://www.jaia.tech/careers/',
               'expected_url': 'https://www.jaia.tech/careers/',
               'url': 'https://www.jaia.tech/careers/'},
 'COMP-0360': {'ats': 'Jobvite',
               'company': 'Liquid Robotics',
               'evidence': 'https://jobs.jobvite.com/liquid-robotics-inc/job/oazMzfwO',
               'expected_url': 'https://jobs.jobvite.com/liquid-robotics-inc/job/oazMzfwO',
               'url': 'https://jobs.jobvite.com/liquid-robotics-inc/jobs'},
 'COMP-0364': {'ats': 'Teamtailor',
               'company': 'Leaf Space',
               'evidence': 'https://leafspace.teamtailor.com/jobs',
               'expected_url': '',
               'url': 'https://leafspace.teamtailor.com/jobs'},
 'COMP-0365': {'ats': 'Ashby',
               'company': 'Slingshot Aerospace',
               'evidence': 'https://www.slingshot.space/careers',
               'expected_url': 'https://www.slingshot.space/careers',
               'url': 'https://jobs.ashbyhq.com/slingshot-aerospace'},
 'COMP-0366': {'ats': 'Greenhouse',
               'company': 'True Anomaly',
               'evidence': 'https://www.trueanomaly.space/careers',
               'expected_url': 'https://www.trueanomaly.space/careers',
               'url': 'https://boards.greenhouse.io/trueanomalyinc'},
 'COMP-0367': {'ats': 'Greenhouse',
               'company': 'K2 Space',
               'evidence': 'https://www.k2space.com/careers',
               'expected_url': 'https://www.k2space.com/careers',
               'url': 'https://boards.greenhouse.io/k2spacecorporation'},
 'COMP-0368': {'ats': 'Greenhouse',
               'company': 'BlackSky',
               'evidence': 'Official BlackSky careers page',
               'expected_url': 'https://blacksky.com/company/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/blacksky/jobs?content=true'},
 'COMP-0369': {'ats': 'Greenhouse',
               'company': 'LeoLabs',
               'evidence': 'Official LeoLabs careers page',
               'expected_url': 'https://leolabs.space/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/leolabsinc/jobs?content=true'},
 'COMP-0370': {'ats': 'Greenhouse',
               'company': 'Planet Labs',
               'evidence': 'https://www.planet.com/company/careers/',
               'expected_url': 'https://www.planet.com/company/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/planetlabs/jobs?content=true'},
 'COMP-0371': {'ats': 'Greenhouse',
               'company': 'HawkEye 360',
               'evidence': 'Official HawkEye 360 Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/hawkeye360',
               'url': 'https://boards-api.greenhouse.io/v1/boards/hawkeye360/jobs?content=true'},
 'COMP-0372': {'ats': 'Workable',
               'company': 'Umbra',
               'evidence': 'https://umbra.space/careers-old/job-openings/',
               'expected_url': 'https://umbra.space/careers/',
               'url': 'https://apply.workable.com/umbra-1/'},
 'COMP-0373': {'ats': 'Ashby',
               'company': 'ICEYE',
               'evidence': 'https://www.iceye.com/careers/positions',
               'expected_url': 'https://www.iceye.com/careers',
               'url': 'https://jobs.ashbyhq.com/iceye'},
 'COMP-0375': {'ats': 'Greenhouse',
               'company': 'Muon Space',
               'evidence': 'Official Muon Space Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/muonspace',
               'url': 'https://boards-api.greenhouse.io/v1/boards/muonspace/jobs?content=true'},
 'COMP-0376': {'ats': 'Greenhouse',
               'company': 'Voyager Technologies',
               'evidence': 'Official Voyager Technologies careers page',
               'expected_url': 'https://voyagertechnologies.com/company/join-us/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/voyagertechnologiesinc/jobs?content=true'},
 'COMP-0379': {'ats': 'BambooHR',
               'company': 'Blue Canyon Technologies',
               'evidence': 'https://www.bluecanyontech.com/careers/',
               'expected_url': 'https://www.bluecanyontech.com/careers/',
               'url': 'https://bluecanyontech.bamboohr.com/careers'},
 'COMP-0380': {'ats': 'Ashby',
               'company': 'Apex Space',
               'evidence': 'https://www.apexspace.com/careers',
               'expected_url': 'https://www.apexspace.com/careers',
               'url': 'https://api.ashbyhq.com/posting-api/job-board/apex-technology-inc?includeCompensation=true'},
 'COMP-0382': {'ats': 'Greenhouse',
               'company': 'Capella Space',
               'evidence': 'https://www.capellaspace.com/careers',
               'expected_url': 'https://www.capellaspace.com/careers',
               'url': 'https://boards.greenhouse.io/capellaspace'},
 'COMP-0385': {'ats': 'Greenhouse',
               'company': 'Spire Global',
               'evidence': 'https://spire.com/careers/job-openings/',
               'expected_url': 'https://spire.com/careers/',
               'url': 'https://boards.greenhouse.io/spire'},
 'COMP-0386': {'ats': 'Lever',
               'company': 'Orbital Sidekick',
               'evidence': 'https://www.orbitalsidekick.com/careers',
               'expected_url': 'https://www.orbitalsidekick.com/careers',
               'url': 'https://api.lever.co/v0/postings/orbitalsidekick'},
 'COMP-0392': {'ats': 'Greenhouse',
               'company': 'DMC',
               'evidence': 'Official DMC careers page',
               'expected_url': 'https://www.dmcinfo.com/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/dmcengineering/jobs?content=true'},
 'COMP-0394': {'ats': 'Greenhouse',
               'company': 'Interstates',
               'evidence': 'Official Interstates careers page',
               'expected_url': 'https://www.interstates.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/interstates/jobs?content=true'},
 'COMP-0396': {'ats': 'ADP',
               'company': 'Applied Manufacturing Technologies',
               'evidence': 'Official Applied Manufacturing Technologies ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=80863f96-9d3a-484a-b4a3-132678e773cf&lang=en_US',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=80863f96-9d3a-484a-b4a3-132678e773cf&ccId=19000101_000001&lang=en_US'},
 'COMP-0404': {'ats': 'BreezyHR',
               'company': 'Matrix Technologies',
               'evidence': 'https://www.matrixti.com/current-opportunities',
               'expected_url': 'https://www.matrixti.com/current-opportunities',
               'url': 'https://matrix-technologies-inc.breezy.hr/'},
 'COMP-0409': {'ats': 'Lever',
               'company': 'JMA Wireless',
               'evidence': 'https://jmawireless.com/careers/',
               'expected_url': 'https://jmawireless.com/careers/',
               'url': 'https://api.lever.co/v0/postings/jmawireless'},
 'COMP-0410': {'ats': 'ADP',
               'company': 'Betacom',
               'evidence': 'Official Betacom ADP careers board',
               'expected_url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=6acb95c5-e914-49e7-a177-65acde28610c&lang=en_US',
               'url': 'https://workforcenow.adp.com/mascsr/default/careercenter/public/events/staffing/v1/job-requisitions?cid=6acb95c5-e914-49e7-a177-65acde28610c&ccId=19000101_000001&lang=en_US'},
 'COMP-0415': {'ats': 'Greenhouse',
               'company': 'Dragos',
               'evidence': 'Official Dragos Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/dragos',
               'url': 'https://boards-api.greenhouse.io/v1/boards/dragos/jobs?content=true'},
 'COMP-0417': {'ats': 'Greenhouse',
               'company': 'Nozomi Networks',
               'evidence': 'Official Nozomi Networks Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/nozominetworks',
               'url': 'https://boards-api.greenhouse.io/v1/boards/nozominetworks/jobs?content=true'},
 'COMP-0418': {'ats': 'Jobvite',
               'company': 'Forescout',
               'evidence': 'https://www.forescout.com/company/careers/',
               'expected_url': 'https://www.forescout.com/company/careers/',
               'url': 'https://jobs.jobvite.com/forescout/jobs'},
 'COMP-0420': {'ats': 'Lever',
               'company': 'Xage Security',
               'evidence': 'https://xage.com/careers/',
               'expected_url': 'https://xage.com/careers/',
               'url': 'https://api.lever.co/v0/postings/xage-security'},
 'COMP-0421': {'ats': 'SmartRecruiters',
               'company': 'Armis',
               'evidence': 'https://www.armis.com/armis-careers/',
               'expected_url': 'https://www.armis.com/armis-careers/',
               'url': 'https://careers.smartrecruiters.com/Armis'},
 'COMP-0431': {'ats': 'Greenhouse',
               'company': 'Astronics',
               'evidence': 'Official Astronics careers page',
               'expected_url': 'https://www.astronics.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/astronicscorporation/jobs?content=true'},
 'COMP-0438': {'ats': 'ADP',
               'company': 'Astronautics Corporation of America',
               'evidence': 'https://www.astronautics.com/careers/',
               'expected_url': 'https://www.astronautics.com/careers/',
               'url': 'https://myjobs.adp.com/astronautics'},
 'COMP-0443': {'ats': 'Jibe',
               'company': 'Astrion',
               'evidence': 'https://astrion.us/',
               'expected_url': '',
               'url': 'https://careers.astrion.us/jobs'},
 'COMP-0446': {'ats': 'Jibe',
               'company': 'Systems Planning & Analysis (SPA)',
               'evidence': 'https://spa.com/careers/',
               'expected_url': 'https://spa.com/careers/',
               'url': 'https://spa.jibeapply.com/jobs'},
 'COMP-0450': {'ats': 'Greenhouse',
               'company': 'CFD Research',
               'evidence': 'Official CFD Research careers page',
               'expected_url': 'https://www.cfd-research.com/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/cfdresearchcorporation/jobs?content=true'},
 'COMP-0452': {'ats': 'Greenhouse',
               'company': 'Raft',
               'evidence': 'Official Raft careers page',
               'expected_url': 'https://teamraft.com/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/raft/jobs?content=true'},
 'COMP-0455': {'ats': 'Greenhouse',
               'company': 'Govini',
               'evidence': 'Official Govini careers page',
               'expected_url': 'https://air.ai/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/air/jobs?content=true'},
 'COMP-0456': {'ats': 'HiBob',
               'company': 'Primer',
               'evidence': 'Official Primer careers page links the employer-scoped HiBob careers site.',
               'expected_url': 'https://www.primer.ai/company/careers',
               'expected_urls': ['https://primer.ai/company/careers'],
               'url': 'https://primertechnology.careers.hibob.com/'},
 'COMP-0458': {'ats': 'Lever',
               'company': 'Reveal Technology',
               'evidence': 'https://revealtech.ai/company',
               'expected_url': 'https://www.revealtech.ai/team',
               'url': 'https://api.lever.co/v0/postings/revealtech'},
 'COMP-0459': {'ats': 'Greenhouse',
               'company': 'Shift5',
               'evidence': 'Official Shift5 careers page',
               'expected_url': 'https://shift5.io/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/shift5/jobs?content=true'},
 'COMP-0462': {'ats': 'Greenhouse',
               'company': 'TurbineOne',
               'evidence': 'https://www.turbineone.com/careers',
               'expected_url': 'https://www.turbineone.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/turbineone/jobs?content=true'},
 'COMP-0463': {'ats': 'Ashby',
               'company': 'EdgeRunner AI',
               'evidence': 'https://www.edgerunnerai.com/careers',
               'expected_url': 'https://www.edgerunnerai.com/careers',
               'url': 'https://api.ashbyhq.com/posting-api/job-board/edgerunner-ai?includeCompensation=true'},
 'COMP-0464': {'ats': 'Greenhouse',
               'company': 'DEFCON AI',
               'evidence': 'https://www.defconai.com/careers',
               'expected_url': 'https://www.defconai.com/careers',
               'url': 'https://boards.greenhouse.io/defcon'},
 'COMP-0466': {'ats': 'Greenhouse',
               'company': 'Scale AI',
               'evidence': 'https://scale.com/careers',
               'expected_url': 'https://scale.com/careers',
               'url': 'https://boards-api.greenhouse.io/v1/boards/scaleai/jobs?content=true'},
 'COMP-0471': {'ats': 'Greenhouse',
               'company': 'Mark43',
               'evidence': 'Official Mark43 careers page',
               'expected_url': 'https://mark43.com/company/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/mark43/jobs?content=true'},
 'COMP-0478': {'ats': 'Greenhouse',
               'company': 'Parallel Systems',
               'evidence': 'https://www.moveparallel.com/careers',
               'expected_url': 'https://www.moveparallel.com/careers',
               'url': 'https://boards.greenhouse.io/parallel'},
 'COMP-0481': {'ats': 'BambooHR',
               'company': 'SafeAI',
               'evidence': 'https://www.safeai.ai/',
               'expected_url': 'https://www.safeai.ai/',
               'url': 'https://safeai.bamboohr.com/careers'},
 'COMP-0482': {'ats': 'Ashby',
               'company': 'Venti Technologies',
               'evidence': 'https://ventitech.ai/careers',
               'expected_url': 'https://ventitech.ai/careers',
               'url': 'https://jobs.ashbyhq.com/GoVenti'},
 'COMP-0483': {'ats': 'Rippling',
               'company': 'Cyngn',
               'evidence': 'https://www.cyngn.com/company/careers',
               'expected_url': 'https://www.cyngn.com/company/careers',
               'url': 'https://ats.rippling.com/cyngn/jobs'},
 'COMP-0484': {'ats': 'Greenhouse',
               'company': 'Third Wave Automation',
               'evidence': 'Official Third Wave Automation Greenhouse board',
               'expected_url': 'https://job-boards.greenhouse.io/thirdwaveautomation',
               'url': 'https://boards-api.greenhouse.io/v1/boards/thirdwaveautomation/jobs?content=true'},
 'COMP-0488': {'ats': 'COMROD careers',
               'company': 'COMROD',
               'evidence': 'https://www.comrod.com/about/careers/',
               'expected_url': 'https://www.comrod.com/about/careers/',
               'url': 'https://www.comrod.com/about/careers/'},
 'COMP-0495': {'ats': 'Rippling',
               'company': 'Overland AI',
               'evidence': 'Official Overland AI careers page',
               'expected_url': 'https://www.overland.ai/careers',
               'url': 'https://ats.rippling.com/overland-ai/jobs'},
 'COMP-0496': {'ats': 'Ashby',
               'company': 'Scout AI',
               'evidence': 'Official Scout AI careers page embeds the employer-scoped Ashby board scout-ai; current public inventory has 26 listed postings.',
               'expected_url': 'https://www.scoutco.ai/careers',
               'expected_urls': ['https://scoutco.ai/careers', 'https://scoutco.ai/careers/', 'https://job-boards.greenhouse.io/scoutai'],
               'url': 'https://api.ashbyhq.com/posting-api/job-board/scout-ai'},
 'COMP-0497': {'ats': 'Greenhouse',
               'company': 'Auterion',
               'evidence': 'Official Auterion careers page',
               'expected_url': 'https://auterion.com/company/careers/',
               'url': 'https://boards-api.greenhouse.io/v1/boards/auterion/jobs?content=true'},
 'COMP-0498': {'ats': 'Ashby',
               'company': 'Swarm Aero',
               'evidence': 'https://www.swarm.aero/contact',
               'expected_url': 'https://job-boards.greenhouse.io/swarmaero',
               'url': 'https://jobs.ashbyhq.com/swarmaero'},
 'COMP-0499': {'ats': 'JazzHR',
               'company': 'Near Earth Autonomy',
               'evidence': 'https://jobs.nearearth.aero/',
               'expected_url': 'https://jobs.nearearth.aero/',
               'url': 'https://jobs.nearearth.aero/apply'},
 'COMP-0500': {'ats': 'Lever',
               'company': 'Merlin Labs',
               'evidence': 'https://careers.merlinlabs.com/',
               'expected_url': 'https://careers.merlinlabs.com/',
               'url': 'https://jobs.lever.co/merlinlabs'},
 'COMP-0503': {'ats': 'BambooHR',
               'company': 'Lunar Outpost',
               'evidence': 'https://www.lunaroutpost.com/careers',
               'expected_url': 'https://www.lunaroutpost.com/careers',
               'url': 'https://lunaroutpost.bamboohr.com/careers'},
 'COMP-0504': {'ats': 'Greenhouse',
               'company': 'Varda Space Industries',
               'evidence': 'https://www.varda.com/careers',
               'expected_url': 'https://www.varda.com/careers',
               'url': 'https://boards.greenhouse.io/vardaspace'},
 'COMP-0507': {'ats': 'Ashby',
               'company': 'Xona Space Systems',
               'evidence': 'https://www.xonaspace.com/careers',
               'expected_url': 'https://www.xonaspace.com/careers',
               'url': 'https://api.ashbyhq.com/posting-api/job-board/xona-space?includeCompensation=true'},
 'COMP-0509': {'ats': 'Ashby',
               'company': 'Radar',
               'evidence': 'https://radar.com/careers',
               'expected_url': 'https://radar.com/careers',
               'url': 'https://jobs.ashbyhq.com/radar'}}


# Revalidated public employer links, 2026-10-21. Provider labels are pinned
# only for these exact employers and source URLs; a generic "Shared ATS"
# label must never authorize importing an unverified parent's whole board.
REPAIRS['COMP-0143']['url'] = 'https://us231.dayforcehcm.com/CandidatePortal/en-US/multitech'
REPAIRS['COMP-0143']['expected_urls'] = [
    'https://us231.dayforcehcm.com/CandidatePortal/en-US/multitech',
]
REPAIRS['COMP-0284']['expected_urls'] = ['https://www.onlogic.com/about/careers/']
REPAIRS['COMP-0364']['expected_urls'] = ['https://leafspace.teamtailor.com/']
REPAIRS.update({
    'COMP-0247': {
        'company': 'Omron Automation',
        'ats': 'OMRON IAB regional manifest',
        'expected_url': 'https://automation.omron.com/en/us/careers/',
        'expected_urls': [
            'https://careers.omron.com/content/Job-Opportunities/?locale=en_US',
            'https://careers.omron.com/viewalljobs/',
        ],
        'url': 'https://careers.omron.com/content/Job-Opportunities/?locale=en_US',
        'evidence': 'Official OMRON global careers manifest: ADP Americas, IAB-filtered SuccessFactors Asia Pacific/EMEA, and official Japan/Greater China handoffs.',
    },
    'COMP-0186': {
        'company': 'DroneDeploy',
        'ats': 'Lever',
        'expected_url': 'https://dronedeploy.com/about/careers',
        'expected_urls': [
            'https://dronedeploy.com/about/careers/',
            'https://www.dronedeploy.com/careers',
            'https://www.dronedeploy.com/careers/',
        ],
        'url': 'https://api.lever.co/v0/postings/dronedeploy',
        'evidence': (
            'DroneDeploy official careers page states that DroneDeploy roles are '
            'now listed on Procore after the acquisition; its public employer '
            'Lever board remains the verified source for the DroneDeploy inventory.'
        ),
    },
    'COMP-0486': {
        'company': 'Haivision', 'ats': 'Haivision',
        'expected_url': 'https://www.haivision.com/about/careers/',
        'url': 'https://www.haivision.com/about/careers/',
        'evidence': 'Official Haivision static careers page exposes exactly four current job detail links.'
    },
    'COMP-0411': {
        'company': 'Airspan Networks', 'ats': 'WordPress careers',
        'expected_url': 'https://airspan.com/careers/airspan-careers/',
        'url': 'https://airspan.com/careers/airspan-careers/',
        'evidence': 'Official Airspan careers page and first-party WordPress jobs endpoint; informational resume-intake post excluded by exact title.'
    },
    'COMP-0399': {
        'company': 'Re:Build Optimation', 'ats': 'Greenhouse',
        'expected_url': 'https://rebuildmanufacturing.com/careers/all-openings/',
        'url': 'https://boards-api.greenhouse.io/v1/boards/rebuildmanufacturing/jobs?content=true',
        'evidence': 'Official Re:Build careers page links the shared Greenhouse board; exact office Re:Build Optimation Technology is the verified 20-posting scope.'
    },
    # Robotics and counter-UAS employers selected for the October 2026
    # integration batch.  Browser entries stay employer-scoped until a
    # stable public ATS endpoint is verified; the two Greenhouse entries use
    # the shared Axon/Dedrone and DroneSense boards respectively.
    'COMP-0151': {'company': 'Rohde & Schwarz USA', 'ats': 'Rohde & Schwarz USA careers',
                  'expected_url': 'https://www.rohde-schwarz.com/us/career/jobs/career-jobboard_251573.html',
                  'expected_urls': ['https://www.co.rohde-schwarz.com/us/career/jobs/career-jobboard_251573.html'],
                  'url': 'https://www.rohde-schwarz.com/us/career/jobs/career-jobboard_251573.html',
                  'evidence': 'Official Rohde & Schwarz USA job board; the USA filter and offset pages expose the complete employer-scoped inventory.'},
    'COMP-0157': {'company': 'D-Fend Solutions', 'ats': 'Lever',
                  'expected_url': 'https://d-fendsolutions.com/about-us/careers/',
                  'expected_urls': ['https://d-fendsolutions.com/about-us/careers/', 'https://d-fendsolutions.com/careers/'],
                  'url': 'https://api.lever.co/v0/postings/d-fendsolutions',
                  'evidence': 'Official D-Fend careers page embeds the employer-scoped Lever board'},
    'COMP-0158': {'company': 'Dedrone by Axon', 'ats': 'Greenhouse',
                  'expected_url': 'https://www.dedrone.com/careers',
                  'url': 'https://job-boards.greenhouse.io/axon',
                  'evidence': 'Public Axon Greenhouse board contains Dedrone postings'},
    'COMP-0159': {'company': 'Fortem Technologies', 'ats': 'Paylocity',
                  'expected_url': 'https://fortemtech.com/careers/',
                  'expected_urls': ['https://fortemtech.com/careers/',
                                    'https://fortemtech.com/careers',
                                    'https://www.linkedin.com/jobs/search/?currentJobId=2980017271&f_C=10640207&geoId=92000000'],
                  'url': 'https://recruiting.paylocity.com/recruiting/jobs/All/fa9b835a-8112-420d-9c09-631d7b67b31c/FORTEM-TECHNOLOGIES',
                  'evidence': 'Official Fortem Technologies site links its employer-scoped Paylocity board; normal replay verified 18 full postings and stable reread.'},
    'COMP-0166': {'company': 'Black River Systems Company', 'ats': 'Black River WordPress',
                  'expected_url': 'https://www.blackriversystems.com/careers',
                  'expected_urls': ['https://www.blackriversystems.com/careers', 'https://www.blackriversystems.com/careers/'],
                  'url': 'https://www.blackriversystems.com/job-opportunities/',
                  'evidence': 'Official Black River careers page links a first-party WordPress job-opportunities inventory with 14 full postings.'},
    'COMP-0167': {'company': 'Perennial Autonomy', 'ats': 'Perennial Autonomy careers',
                  'expected_url': 'https://www.perennialautonomy.com/',
                  'expected_urls': ['https://www.perennialautonomy.com/',
                                    'https://www.perennialautonomy.com/careers',
                                    'https://www.perennialrobotics.com/careers'],
                  'url': 'https://www.perennialautonomy.com/',
                  'evidence': 'Official Perennial Autonomy website; current public site exposes no employer-scoped ATS or verifiable job-posting inventory.'},
    'COMP-0169': {'company': 'SkySafe', 'ats': 'Direct inquiry',
                  'expected_url': 'https://www.skysafe.io/contact',
                  'expected_urls': ['https://www.skysafe.io/contact',
                                    'https://www.skysafe.io/careers'],
                  'url': 'https://www.skysafe.io/contact',
                  'evidence': 'Official SkySafe site; no public employer-scoped ATS verified'},
    'COMP-0171': {'company': 'Freefly Systems', 'ats': 'Freefly Careers',
                  'expected_url': 'https://freeflysystems.com/careers/open',
                  'url': 'https://freeflysystems.com/careers/open',
                  'evidence': 'Official Freefly careers portal exposes 15 structured first-party postings with full detail pages.'},
    'COMP-0172': {'company': 'Inspired Flight Technologies', 'ats': 'Browser',
                  'expected_url': 'https://www.inspiredflight.com/careers',
                  'url': 'https://www.inspiredflight.com/careers',
                  'evidence': 'Official Inspired Flight careers page'},
    'COMP-0173': {'company': 'ModalAI', 'ats': 'Browser',
                  'expected_url': 'https://modalai.com/careers',
                  'url': 'https://modalai.com/careers',
                  'evidence': 'Official ModalAI careers page'},
    'COMP-0174': {'company': 'Quantum Systems USA', 'ats': 'Browser',
                  'expected_url': 'https://quantum-systems.com/careers/',
                  'url': 'https://quantum-systems.com/careers/',
                  'evidence': 'Official Quantum Systems careers page'},
    'COMP-0175': {'company': 'XTEND', 'ats': 'WordPress careers',
                  'expected_url': 'https://www.xtend.me/careers',
                  'expected_urls': ['https://www.xtend.me/careers', 'https://www.xtend.me/careers/', 'https://xtend.me/careers/'],
                  'url': 'https://xtend.me/careers/',
                  'evidence': 'Official XTEND WordPress careers API exposes the complete employer-scoped career inventory.'},
    'COMP-0180': {'company': 'Ascent AeroSystems', 'ats': 'Gusto',
                  'expected_url': 'https://ascentaerosystems.com/careers/',
                  'url': 'https://jobs.gusto.com/boards/robinson-unmanned-ab0be6b1-c413-41d2-9d68-f62c878589e4',
                  'evidence': 'Official Ascent AeroSystems careers page now identifies the acquired business as Robinson Unmanned and links its employer-scoped Gusto board'},
    'COMP-0182': {'company': 'Aero Systems West', 'ats': 'Browser',
                  'expected_url': 'https://aerosystemswest.com/careers/',
                  'url': 'https://aerosystemswest.com/careers/',
                  'evidence': 'Official Aero Systems West careers page'},
    'COMP-0184': {'company': 'uAvionix', 'ats': 'Shared ATS',
                  'expected_url': 'https://uavionix.com/careers/',
                  'url': 'https://uavionix.com/careers/',
                  'evidence': 'Official uAvionix careers page; ATS requires confirmation'},
    'COMP-0185': {'company': 'DroneSense', 'ats': 'Greenhouse',
                  'expected_url': 'https://www.dronesense.com/careers',
                  'url': 'https://job-boards.greenhouse.io/dronesense',
                  'evidence': 'Official DroneSense careers page and public Greenhouse board'},
    'COMP-0200': {'company': 'Symbotic', 'ats': 'Workday',
                  'expected_url': 'https://www.symbotic.com/careers/jobs/',
                  'url': 'https://symbotic.wd504.myworkdayjobs.com/Symbotic',
                  'evidence': 'The rendered Symbotic careers listing exposes Load More; each Apply Now link targets the employer-scoped Symbotic Workday tenant.'},
    'COMP-0221': {'company': 'Gatik', 'ats': 'Greenhouse',
                  'expected_url': 'https://gatik.ai/careers/',
                  'expected_urls': ['https://gatik.ai/careers/', 'https://www.gatik.ai/careers/', 'https://archive.gatik.ai/careers/'],
                  'url': 'https://boards-api.greenhouse.io/v1/boards/gatikaiinc/jobs?content=true',
                  'evidence': 'Official Gatik careers redirect and employer-scoped Greenhouse board gatikaiinc expose 67 full postings.'},
    'COMP-0227': {'company': 'Foretellix', 'ats': 'Foretellix careers',
                  'expected_url': 'https://www.foretellix.com/career/',
                  'url': 'https://www.foretellix.com/career/',
                  'evidence': 'Official Foretellix careers page with validated explicit zero state'},
    'COMP-0229': {'company': 'Polymath Robotics', 'ats': 'Y Combinator',
                  'expected_url': 'https://www.ycombinator.com/companies/polymath-robotics/jobs',
                  'url': 'https://www.ycombinator.com/companies/polymath-robotics/jobs',
                  'evidence': 'Y Combinator company jobs page lists Polymath Robotics roles'},
})

# Calytrix's current official site no longer publishes a careers route.  Keep
# the browser fallback pinned to the employer homepage until Calytrix exposes a
# first-party jobs destination; never infer an empty inventory from aggregators.
REPAIRS.update({
    'COMP-0339': {
        'company': 'Calytrix Technologies',
        'ats': 'Browser',
        'expected_url': 'https://www.calytrix.com/',
        'expected_urls': [
            'https://calytrix.com/',
            'https://calytrix.com/careers/',
            'https://calytrix.com/careers',
            'https://www.calytrix.com/careers/',
            'https://www.calytrix.com/careers',
        ],
        'url': 'https://www.calytrix.com/',
        'evidence': (
            'Official Calytrix homepage is the only current first-party recruiting '
            'source. Its navigation exposes no careers/jobs link; /careers/ is a '
            'verified 404; robots.txt points to a WordPress sitemap whose only '
            'index is a users sitemap. No employer-scoped public ATS or complete '
            'first-party job inventory was established. Browser routing must fail '
            'closed and must not infer zero jobs from third-party snippets.'
        ),
    },
})

# Additional employer-scoped boards from the full Companies tab.  These are
# exact public ATS endpoints already identified in the sheet; keeping them
# pinned here lets the normal adapters validate pagination, details, and
# final inventory without guessing a parent-company scope.
REPAIRS.update({
    'COMP-0023': {'company': 'ENSCO', 'ats': 'Greenhouse',
                  'expected_url': 'https://job-boards.greenhouse.io/ensco',
                  'url': 'https://job-boards.greenhouse.io/ensco',
                  'evidence': 'Employer-scoped ENSCO Greenhouse board from the Companies tab.'},
    'COMP-0026': {'company': 'Research Innovations, Inc. (RII)', 'ats': 'Lever',
                  'expected_url': 'https://jobs.lever.co/researchinnovations.com',
                  'url': 'https://api.lever.co/v0/postings/researchinnovations.com',
                  'evidence': 'Employer-scoped RII Lever board from the Companies tab.'},
    'COMP-0027': {'company': 'Two Six Technologies', 'ats': 'Greenhouse',
                  'expected_url': 'https://twosixtech.com/careers/current-opportunities/',
                  'url': 'https://job-boards.greenhouse.io/twosixtechnologies',
                  'evidence': 'Official Two Six careers page links the employer-scoped Greenhouse board.'},
    'COMP-0028': {'company': 'STR', 'ats': 'Greenhouse',
                  'expected_url': 'https://job-boards.greenhouse.io/systemstechnologyresearch/jobs/4701225006',
                  'url': 'https://job-boards.greenhouse.io/systemstechnologyresearch',
                  'evidence': 'Employer-scoped STR Greenhouse board; a single posting URL is normalized to the complete board.'},
    'COMP-0051': {'company': 'Anduril Industries', 'ats': 'Greenhouse',
                  'expected_url': 'https://boards.greenhouse.io/andurilindustries',
                  'url': 'https://boards.greenhouse.io/andurilindustries',
                  'evidence': 'Employer-scoped Anduril Greenhouse board from the Companies tab.'},
    'COMP-0052': {'company': 'Shield AI', 'ats': 'Lever',
                  'expected_url': 'https://jobs.lever.co/shieldai',
                  'url': 'https://api.lever.co/v0/postings/shieldai',
                  'evidence': 'Employer-scoped Shield AI Lever board from the Companies tab.'},
    'COMP-0053': {'company': 'Palantir Technologies', 'ats': 'Lever',
                  'expected_url': 'https://jobs.lever.co/palantir',
                  'url': 'https://api.lever.co/v0/postings/palantir',
                  'evidence': 'Employer-scoped Palantir Lever board from the Companies tab.'},
    'COMP-0054': {'company': 'Saronic Technologies', 'ats': 'Ashby',
                  'expected_url': 'https://jobs.ashbyhq.com/saronic',
                  'url': 'https://api.ashbyhq.com/posting-api/job-board/saronic?includeCompensation=true',
                  'evidence': 'Employer-scoped Saronic Ashby board from the Companies tab.'},
})

REPAIRS.update({
    'COMP-0001': {
        'company': 'CACI International', 'ats': 'Eightfold',
        'expected_url': 'https://careers.caci.com/',
        'url': 'https://searchcareers.caci.com/careers',
        'evidence': 'https://searchcareers.caci.com/careers',
    },
    'COMP-0098': {
        'company': 'Blue Origin', 'ats': 'Workday',
        'expected_url': 'https://www.blueorigin.com/careers',
        'url': 'https://blueorigin.wd5.myworkdayjobs.com/BlueOrigin',
        'evidence': 'https://www.blueorigin.com/careers/search',
    },
    'COMP-0260': {
        'company': 'Advanced Navigation', 'ats': 'Rippling',
        'expected_url': 'https://www.advancednavigation.com/careers/',
        'url': 'https://ats.rippling.com/advanced-navigation/jobs',
        'evidence': 'Official employer rr-job-board data-job-board-id=advanced-navigation; legacy Lever tenant returns 404',
    },
    'COMP-0261': {
        'company': 'SBG Systems', 'ats': 'Teamtailor',
        'expected_url': 'https://career.sbg-systems.com/',
        'url': 'https://career.sbg-systems.com/jobs',
        'evidence': 'https://career.sbg-systems.com/jobs',
    },
    'COMP-0274': {
        'company': 'Particle', 'ats': 'Particle UKG',
        'expected_url': 'https://www.particle.io/careers/',
        'url': 'https://recruiting2.ultipro.com/DIG1008DIGI/JobBoard/bf7d79dc-5bb9-447e-be77-bc5713185792',
        'evidence': 'Particle official careers page chains to Digi after acquisition; Digi official careers links this employer-scoped UKG board. Legacy Rippling 404 is migration evidence only.',
    },
    'COMP-0390': {
        'company': 'Vertech', 'ats': 'Paycor Recruiting',
        'expected_url': 'https://www.vertech.com/open-positions',
        'url': 'https://recruitingbypaycor.com/career/CareerHome.action?clientId=8a7882675524475901552826e45f0102',
        'evidence': 'Official employer Newton iframe redirects to this Paycor client',
    },
    'COMP-0501': {
        'company': 'Reliable Robotics', 'ats': 'Ashby',
        'expected_url': 'https://reliable.co/careers',
        'url': 'https://jobs.ashbyhq.com/reliable-robotics',
        'evidence': 'Rendered official careers page All job openings link',
    },
})

# Independently verified, employer-scoped repairs added during the current
# inventory-reconciliation pass.  Each entry is intentionally exact-ID,
# exact-name and exact-source guarded by repair_source below.
REPAIRS.update({
    'COMP-0042': {'company': 'BlackTree Technology', 'ats': 'BlackTree careers', 'expected_url': 'https://blacktree.com.au/careers/', 'url': 'https://blacktree.com.au/careers/', 'evidence': 'Official careers page lists its three in-demand positions'},
    'COMP-0062': {'company': 'Sempre', 'ats': 'SEMPRE careers', 'expected_url': 'https://sempre.ai/careers', 'url': 'https://sempre.ai/careers', 'evidence': 'Official careers page explicitly reports no current openings'},
    'COMP-0050': {'company': 'Physical Sciences Inc.', 'ats': 'PSI careers', 'expected_url': 'https://www.psicorp.com/careers/', 'url': 'https://www.psicorp.com/careers/open-positions/', 'evidence': 'Official PSI careers page links its public openings search'},
    'COMP-0118': {'company': 'Hughes Network Systems', 'ats': 'Hughes filtered EchoStar', 'expected_url': 'https://www.hughes.com/careers', 'expected_urls': ['https://www.hughes.com/careers','https://www.hughes.com/who-we-are/life-at-hughes-echostar'], 'url': 'https://jobs.echostar.com/jobs?tags4=Hughes', 'evidence': 'Official Hughes careers page links the explicit tags4=Hughes EchoStar board filter.'},
    'COMP-0121': {'company': 'Telesat', 'ats': 'Lever', 'expected_url': 'https://www.telesat.com/careers/', 'expected_urls': ['https://www.telesat.com/careers/', 'https://www.telesat.com/careers'], 'url': 'https://api.lever.co/v0/postings/telesat', 'evidence': 'Official Telesat careers/jobs pages link the employer-scoped public Lever board.'},
    'COMP-0155': {'company': 'Qorvo', 'ats': 'SuccessFactors', 'expected_url': 'https://careers.qorvo.com/', 'expected_urls': ['https://careers.qorvo.com/', 'https://careers.qorvo.com'], 'url': 'https://careers.qorvo.com/search/?locale=en_US', 'evidence': 'Official Qorvo careers portal is the employer-scoped SAP SuccessFactors Jobs2Web board.'},
    'COMP-0041': {'company': 'DataPath', 'ats': 'Paycom', 'expected_url': '', 'expected_urls': ['https://datapath.com/company-overview/careers/'], 'url': 'https://www.paycomonline.net/v4/ats/web.php/portal/13086EB95BB41A9B5ADD096D9EC0EF88/career-page', 'evidence': 'https://datapath.com/company-overview/careers/'},
    'COMP-0096': {'company': 'General Dynamics Mission Systems', 'ats': 'GDMS Careers', 'expected_url': '', 'url': 'https://gdmissionsystems.com/careers/job-search', 'evidence': 'Employer-owned GDMS public search and detail routes'},
    'COMP-0090': {'company': 'Rheinmetall American', 'ats': 'Paycor Recruiting', 'expected_url': '', 'url': 'https://recruitingbypaycor.com/career/CareerHome.action?clientId=8a7883c66c5073a7016cc05b9b6d7672', 'evidence': 'Employer-named public Paycor board'},
    'COMP-0005': {'company': 'Amentum', 'ats': 'Amentum careers', 'expected_url': 'https://www.amentumcareers.com/jobs/search', 'url': 'https://www.amentumcareers.com/jobs/search', 'evidence': 'Official Amentum careers site public listing and job pages'},
    'COMP-0047': {'company': 'Oceaneering Technologies', 'ats': 'Oracle Fusion', 'expected_url': 'https://ebfr.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/jobs', 'url': 'https://ebfr.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/jobs', 'evidence': 'Official Oracle Candidate Experience board, site CX_3001'},
    'COMP-0049': {'company': 'Blue Ridge Envisioneering', 'ats': 'BambooHR', 'expected_url': 'https://www.bre.com/Careers.aspx', 'url': 'https://bryanresearchengineering.bamboohr.com/careers', 'evidence': 'https://www.bre.com/Careers.aspx'},
    'COMP-0061': {'company': 'Picogrid', 'ats': 'Ashby', 'expected_url': 'https://picogrid.com/careers', 'url': 'https://api.ashbyhq.com/posting-api/job-board/picogrid?includeCompensation=true', 'evidence': 'https://picogrid.com/careers'},
    'COMP-0074': {'company': 'Lockheed Martin', 'ats': 'Eightfold', 'expected_url': '', 'expected_urls': ['https://www.lockheedmartin.com/en-us/careers/'], 'url': 'https://lockheedmartin.eightfold.ai/careers', 'evidence': 'Official Lockheed Martin careers landing page links the employer-scoped Eightfold tenant.'},
    'COMP-0002': {'company': 'SAIC', 'ats': 'TalentBrew', 'expected_url': 'https://jobs.saic.com/?bid=5081', 'url': 'https://jobs.saic.com/search/jobs', 'evidence': 'https://jobs.saic.com/search/jobs'},
    'COMP-0003': {'company': 'Leidos', 'ats': 'Workday', 'expected_url': 'https://careers.leidos.com/', 'url': 'https://leidos.wd5.myworkdayjobs.com/External', 'evidence': 'Official careers page targets the Leidos External Workday board'},
    'COMP-0007': {'company': 'Parsons', 'ats': 'Workday', 'expected_url': 'https://jobs.parsons.com/', 'url': 'https://parsons.wd5.myworkdayjobs.com/wday/cxs/parsons/Search', 'evidence': 'https://jobs.parsons.com/career-search'},
    'COMP-0012': {'company': 'Arcfield', 'ats': 'Jibe', 'expected_url': 'https://careers.arcfield.com/careers-home', 'url': 'https://careers.arcfield.com/careers-home', 'evidence': 'Official Arcfield page exposes its public Jibe feed'},
    'COMP-0013': {'company': 'VTG', 'ats': 'Jibe', 'expected_url': 'https://careers.vtgdefense.com/', 'url': 'https://careers.vtgdefense.com/', 'evidence': 'Official VTG page exposes its public Jibe feed'},
    'COMP-0015': {'company': 'Fuse Integration', 'ats': 'Workable', 'expected_url': 'https://www.fuseintegration.com/careers/', 'url': 'https://apply.workable.com/fuse-integration/', 'evidence': 'Official Fuse open-positions page embeds this Workable board'},
    'COMP-0073': {'company': 'BAE Systems, Inc.', 'ats': 'Phenom', 'expected_url': 'https://jobs.baesystems.com/global/en/', 'url': 'https://jobs.baesystems.com/global/en/search-results', 'evidence': 'https://jobs.baesystems.com/global/en/'},
    'COMP-0080': {'company': 'HII Mission Technologies', 'ats': 'SuccessFactors', 'expected_url': 'https://www.hii.com/careers', 'url': 'https://jobs.hii-tsd.com/search/?q=&sortColumn=referencedate&sortDirection=desc', 'evidence': 'https://www.hii.com/careers'},
    'COMP-0084': {'company': 'Mercury Systems', 'ats': 'ADP MyJobs', 'expected_url': 'https://www.mrcy.com/careers', 'url': 'https://myjobs.adp.com/mercurysystemscareers', 'evidence': 'https://www.mrcy.com/careers'},
    'COMP-0068': {'company': 'Kratos Defense & Security Solutions', 'ats': 'Kratos careers', 'expected_url': 'https://www.kratosdefense.com/careers', 'url': 'https://kratosdefense.submit4jobs.com/', 'evidence': 'Official Kratos careers page embeds this employer-owned Submit4Jobs portal (cid 85347).'},
    'COMP-0072': {'company': 'General Atomics Aeronautical Systems', 'ats': 'BrassRing', 'expected_url': 'BrassRing (shared parent board)', 'url': 'https://sjobs.brassring.com/TGNewUI/Search/Home/Home?partnerid=25539&siteid=5313', 'evidence': 'https://www.ga.com/careers/ labels this board Search all US Jobs; each public result publishes its employer department.'},
    'COMP-0082': {'company': 'Thales Defense & Security', 'company_aliases': ['Thales Defense & Security, Inc.'], 'ats': 'SuccessFactors', 'expected_url': 'https://www.thalesdsi.com/careers/', 'expected_urls': ['', 'https://careers.thalesdsi.com/?locale=en_US', 'https://careers.thalesdsi.com/', 'https://careers.thalesdsi.com/search/?q='], 'url': 'https://careers.thalesdsi.com/search/?q=', 'evidence': 'Official TDSI careers page identifies the current SuccessFactors/Jobs2Web portal at careers.thalesdsi.com; the prior iCIMS board is retained only as historical evidence.'},
    'COMP-0091': {'company': 'Saab Inc', 'company_aliases': ['Saab, Inc.'], 'ats': 'Workday', 'expected_url': 'https://www.saab.com/markets/united-states/career', 'expected_urls': ['', 'https://www.saab.com/careers', 'https://www.saab.com/career'], 'url': 'https://saabusa.wd1.myworkdayjobs.com/wday/cxs/saabusa/Saab_careers', 'evidence': 'Official Saab US career page links current US openings; public Saab Inc postings resolve to the Saab USA Workday board.'},
    'COMP-0136': {'company': 'Ericsson', 'ats': 'Ericsson Eightfold', 'expected_url': 'https://jobs.ericsson.com/careers', 'expected_urls': ['https://jobs.ericsson.com/', 'https://www.ericsson.com/en/careers'], 'url': 'https://jobs.ericsson.com/careers', 'evidence': 'Official Ericsson Eightfold portal publishes the employer-scoped public search and full position details through its public PCSx endpoints.'},
    'COMP-0147': {'company': 'Moxa', 'ats': 'Taleo', 'expected_url': 'https://www.moxa.work/en', 'expected_urls': ['', 'https://www.moxa.com/en/careers'], 'url': 'https://tas-moxa.taleo.net/careersection/mx_ext/jobsearch.ftl?lang=en', 'evidence': 'Official Moxa careers site directs applicants to the public Oracle Taleo board.'},
    'COMP-0248': {'company': 'Dematic', 'ats': 'Workday', 'expected_url': 'https://www.dematic.com/en-us/about/careers/', 'expected_urls': ['', 'https://www.dematic.com/en-us/about/careers'], 'url': 'https://kiongroup.wd3.myworkdayjobs.com/wday/cxs/kiongroup/KION_SCS', 'evidence': 'Official Dematic careers page states recruiting is through Workday; public Dematic postings resolve to KION SCS Workday.'},
})

# Figure AI through Leaf Space: exact company guards for the next inventory
# slice.  Where a public ATS could not be established safely, retain the
# employer careers page as a Browser route so the browser adapter can inspect
# it without pretending that a generic board is complete.
REPAIRS.update({
    'COMP-0521': {'company': 'Figure AI', 'ats': 'Greenhouse', 'expected_url': '', 'expected_urls': ['https://www.figure.ai/careers', 'https://figure.ai/careers'], 'url': 'https://job-boards.greenhouse.io/figureai', 'evidence': 'Official Figure AI careers page links the public Greenhouse opportunities board.'},
    'COMP-0032': {'company': 'Soar Technology (SoarTech)', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://soartech.com/careers', 'https://www.soartech.com/careers', 'https://www.lyntris.com/careers'], 'url': 'https://lyntris.jobboardhq.com/search', 'evidence': 'Official SoarTech careers page links Lyntris careers and its employer job board; the board is retained as a Browser source until its SoarTech scope is proven.'},
    'COMP-0097': {'company': 'General Dynamics Land Systems', 'ats': 'GD Land Systems', 'expected_url': '', 'expected_urls': ['https://www.gdls.com/careers/', 'https://www.gdls.com/careers'], 'url': 'https://www.gd.com/careers/job-search?state=H4sIAAjv5GoAAx2KQQqAIBQFrxJv3QlaB23atfRLfPS3Sgu1QMS7Z%2B5mmClga4PEiEnpEQcbSY2hCsGzE8JEMBxEwm4ud7PPhJHw8vlIbPUfu%2FRzmYeVvR22HJO41quuGvUDfvIOQ2YAAAA%3D', 'evidence': 'Official GDLS careers page directs to the General Dynamics search filtered by the explicit GD Land Systems business-unit facet; the adapter requires that scope label on every reread.'},
    'COMP-0121': {'company': 'Telesat', 'ats': 'Lever', 'expected_url': '', 'expected_urls': ['https://www.telesat.com/careers/', 'https://www.telesat.com/careers'], 'url': 'https://api.lever.co/v0/postings/telesat', 'evidence': 'Official Telesat careers/jobs pages link the employer-scoped public Lever board.'},
    'COMP-0132': {'company': 'HPE Aruba Networking', 'ats': 'Phenom', 'expected_url': '', 'expected_urls': ['https://careers.hpe.com/us/en/aruba', 'https://careers.hpe.com/us-en/aruba', 'https://careers.hpe.com/aruba', 'https://careers.hpe.com/us/en/networking', 'https://careers.hpe.com/us/en/HPE-juniper-networking'], 'url': 'https://careers.hpe.com/us/en/networking', 'evidence': 'Official HPE careers now publishes a combined Networking landing page covering Aruba and Juniper; no current Aruba-only public inventory was verified.'},
    'COMP-0144': {'company': 'Airgain', 'ats': 'ADP', 'expected_url': '', 'expected_urls': ['https://airgain.com/careers/', 'https://airgain.com/careers'], 'url': 'https://workforcenow.cloud.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=a5bb880d-c347-4e46-9d87-7fa641c11036&lang=en_US&type=JS', 'evidence': 'Official Airgain careers page links this employer-scoped ADP Workforce Now recruitment board.'},
    'COMP-0155': {'company': 'Qorvo', 'ats': 'SuccessFactors', 'expected_url': 'https://careers.qorvo.com/', 'expected_urls': ['https://careers.qorvo.com/', 'https://careers.qorvo.com'], 'url': 'https://careers.qorvo.com/search/?q=&sortColumn=referencedate&sortDirection=desc', 'evidence': 'Official Qorvo careers portal links the exact employer-scoped SAP SuccessFactors Jobs2Web board.'},
    'COMP-0183': {'company': 'ANRA Technologies', 'ats': 'ANRA WordPress', 'expected_url': 'https://www.anratechnologies.com/home/careers/', 'expected_urls': ['https://www.anratechnologies.com/home/careers/', 'https://www.anratechnologies.com/careers/', 'https://www.anratechnologies.com/careers'], 'url': 'https://www.anratechnologies.com/home/careers/', 'evidence': 'Official ANRA careers page exposes six first-party WordPress job posts with full descriptions.'},
    'COMP-0186': {'company': 'DroneDeploy', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://www.dronedeploy.com/careers', 'https://www.dronedeploy.com/careers/'], 'url': 'https://www.dronedeploy.com/careers', 'evidence': 'Official DroneDeploy careers page; ATS endpoint not safely established.'},
    'COMP-0194': {'company': 'Parallel Flight Technologies', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://www.parallelflight.com/careers', 'https://www.parallelflight.com/careers/'], 'url': 'https://www.parallelflight.com/careers', 'evidence': 'Official Parallel Flight careers page; direct application flow is browser-only.'},
    'COMP-0195': {'company': 'Flying Lion', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://flyinglioninc.com/careers', 'https://flyinglioninc.com/careers/'], 'url': 'https://flyinglioninc.com/careers', 'evidence': 'Official Flying Lion careers page; ATS endpoint not safely established.'},
    'COMP-0228': {'company': 'Oxa', 'ats': 'Workable', 'expected_url': '', 'expected_urls': ['https://www.oxa.tech/careers', 'https://www.oxa.tech/careers/', 'https://oxa.tech/careers', 'https://oxa.tech/careers/'], 'url': 'https://apply.workable.com/oxa/', 'evidence': 'Official Oxa careers page links the employer Workable board; the public board currently reports no openings.'},
    'COMP-0238': {'company': 'Caterpillar', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://careers.caterpillar.com/', 'https://careers.caterpillar.com'], 'url': 'https://careers.caterpillar.com/', 'evidence': 'Official Caterpillar careers portal; public employer scope requires browser validation.'},
    'COMP-0240': {'company': 'Komatsu', 'ats': 'SuccessFactors', 'expected_url': '', 'expected_urls': ['https://www.komatsu.com/en-us/careers', 'https://www.komatsu.com/en-us/careers/', 'https://www.komatsu.com/en/careers/', 'https://www.komatsu.com/en/careers'], 'url': 'https://komatsu.jobs/viewalljobs/', 'evidence': 'Official Komatsu careers page links the employer-scoped SAP SuccessFactors/Jobs2Web board at komatsu.jobs; its public inventory is paginated in 50-job path segments.'},
    'COMP-0246': {'company': 'KUKA Robotics', 'ats': 'KUKA', 'expected_url': '', 'expected_urls': ['https://www.kuka.com/en-us/company/careers', 'https://www.kuka.com/en-us/company/careers/'], 'url': 'https://www.kuka.com/en-us/company/careers', 'evidence': 'Official KUKA vacancies feed exposes an explicit KUKA employer facet; 115 KUKA rows are separated from 97 Swisslog subsidiary rows.'},
    'COMP-0269': {'company': 'Uhnder', 'ats': 'TriNet Hire', 'expected_url': '', 'expected_urls': ['https://www.uhnder.com/careers', 'https://www.uhnder.com/careers/'], 'url': 'https://app.trinethire.com/companies/32235-uhnder-inc/jobs', 'evidence': 'Official Uhnder public TriNet Hire board; current board explicitly reports no current openings.'},
    'COMP-0270': {'company': 'Zendar', 'ats': 'Breezy HR', 'expected_url': 'https://www.zendar.io/careers', 'expected_urls': ['https://www.zendar.io/careers', 'https://www.zendar.io/careers/'], 'url': 'https://zendar.breezy.hr/', 'evidence': 'Official Zendar careers page embeds the employer-scoped Breezy HR feed; five complete postings verified.'},
    'COMP-0278': {'company': 'MachineMetrics', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://www.machinemetrics.com/careers', 'https://www.machinemetrics.com/careers/'], 'url': 'https://www.machinemetrics.com/careers/', 'evidence': 'Official MachineMetrics careers page currently publishes featured roles linking to Indeed and LinkedIn; the previously pinned Greenhouse board returns HTTP 404.'},
    'COMP-0289': {'company': 'Kontron', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://www.kontron.com/en/group/careers', 'https://www.kontron.com/en/group/careers/', 'https://www.kontron.com/en/career', 'https://www.kontron.com/en/career/'], 'url': 'https://www.kontron.com/en/group/careers', 'evidence': 'Official Kontron careers page links the verified global Softgarden and Paylocity public job feeds.'},
    'COMP-0315': {'company': 'Iron Bow Technologies', 'ats': 'Greenhouse', 'expected_url': '', 'expected_urls': ['https://ironbow.com/careers', 'https://ironbow.com/careers/', 'https://ironbow.com/all-jobs', 'https://ironbow.com/all-jobs/', 'https://www.ironbow.com/careers/', 'https://www.ironbow.com/careers', 'https://www.ironbow.com/all-jobs', 'https://www.ironbow.com/all-jobs/'], 'url': 'https://boards-api.greenhouse.io/v1/boards/ironbowtechnologies/jobs?content=true', 'evidence': 'Official Iron Bow all-jobs page and observed Job Board module link the employer-scoped Greenhouse board ironbowtechnologies.'},
    'COMP-0324': {'company': 'Vexar Defense', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://vexardefense.com/careers/', 'https://vexardefense.com/careers', 'https://vexardefense.com/'], 'url': 'https://vexardefense.com/', 'evidence': 'Official Vexar Defense homepage is the canonical source; the former /careers/ route is a 404, and the homepage advertises talent recruitment without exposing a public ATS or job inventory.'},
    'COMP-0339': {'company': 'Calytrix Technologies', 'ats': 'Browser', 'expected_url': 'https://www.calytrix.com/careers/', 'expected_urls': ['https://calytrix.com/careers/', 'https://calytrix.com/careers', 'https://www.calytrix.com/careers'], 'url': 'https://www.calytrix.com/careers/', 'evidence': 'Official Calytrix careers site; current canonical host is www.calytrix.com and no employer-scoped public ATS endpoint was safely established.'},
    'COMP-0340': {'company': 'MVRsimulation', 'ats': 'Browser', 'expected_url': 'https://mvrsimulation.com/', 'expected_urls': ['https://mvrsimulation.com/', 'https://www.mvrsimulation.com/', 'https://mvrsimulation.com/careers/', 'https://mvrsimulation.com/careers'], 'url': 'https://mvrsimulation.com/', 'evidence': 'Official MVRsimulation homepage; the live site navigation, sitemap, and robots file expose no public careers route, ATS, job inventory, or full job descriptions. The historical /careers/ route returns 404.'},
    'COMP-0344': {'company': 'Mass Virtual', 'ats': 'Mass Virtual Paylocity', 'expected_url': 'https://www.massvirtual.com/careers/', 'expected_urls': ['https://www.massvirtual.com/careers/', 'https://www.massvirtual.com/careers', 'https://www.massvirtual.com/open-position'], 'url': 'https://recruiting.paylocity.com/recruiting/v2/api/feed/jobs/2df5ac23-47b5-4c64-b536-e7f04caf6ffe', 'evidence': 'Official Mass Virtual Open Positions page embeds a Paylocity feed with three full postings.'},
    'COMP-0354': {'company': 'XOCEAN', 'ats': 'Browser', 'expected_url': '', 'expected_urls': ['https://www.xocean.com/careers/', 'https://www.xocean.com/careers'], 'url': 'https://www.xocean.com/careers/', 'evidence': 'Official XOCEAN careers page; ATS endpoint not safely established.'},
    'COMP-0358': {'company': 'Ocean Power Technologies', 'ats': 'ADP', 'expected_url': '', 'expected_urls': ['https://www.oceanpowertechnologies.com/careers/', 'https://www.oceanpowertechnologies.com/careers'], 'url': 'https://www.oceanpowertechnologies.com/careers/', 'evidence': 'Official Ocean Power Technologies careers page identifies its ADP hiring flow.'},
    'COMP-0361': {'company': 'Fugro', 'ats': 'Workday', 'expected_url': 'https://www.fugro.com/careers', 'expected_urls': ['https://www.fugro.com/careers/'], 'url': 'https://fugro.wd3.myworkdayjobs.com/careers', 'evidence': 'Official Fugro careers page links its public Workday recruitment system at fugro.wd3.myworkdayjobs.com.'},
})

# Aerospace and communications employers selected for the next integration
# batch.  RTX, Collins Aerospace and Raytheon share the RTX Phenom host, but
# each source is pinned to its employer landing scope so a parent inventory is
# never silently assigned to a division.  Boeing BDS likewise remains scoped
# to its official TalentBrew board and is allowed to fail closed if the public
# board cannot establish the division filter.
REPAIRS.update({
    'COMP-0076': {
        'company': 'RTX', 'ats': 'Phenom',
        'expected_url': '',
        'expected_urls': ['https://www.rtx.com/careers', 'https://careers.rtx.com/'],
        'url': 'https://careers.rtx.com/global/en/rtx',
        'evidence': 'https://careers.rtx.com/global/en/rtx',
    },
    'COMP-0077': {
        'company': 'Collins Aerospace', 'ats': 'Phenom',
        'expected_url': '',
        'expected_urls': ['https://careers.rtx.com/global/en/collins-aerospace'],
        'url': 'https://careers.rtx.com/global/en/collins-aerospace',
        'evidence': 'https://careers.rtx.com/global/en/collins-aerospace',
    },
    'COMP-0078': {
        'company': 'Raytheon', 'ats': 'Phenom',
        'expected_url': '',
        'expected_urls': ['https://careers.rtx.com/global/en', 'https://careers.rtx.com/global/en/', 'https://careers.rtx.com/global/en/raytheon'],
        'url': 'https://careers.rtx.com/global/en/raytheon',
        'evidence': 'https://careers.rtx.com/global/en/raytheon',
    },
    'COMP-0079': {
        'company': 'Boeing Defense Space & Security', 'ats': 'TalentBrew',
        'expected_url': '',
        'expected_urls': ['https://jobs.boeing.com/search-jobs'],
        'url': 'https://jobs.boeing.com/search-jobs',
        'evidence': 'https://jobs.boeing.com/search-jobs',
    },
    'COMP-0095': {
        'company': 'L3Harris Technologies', 'ats': 'TalentBrew',
        'expected_url': '',
        'expected_urls': ['https://careers.l3harris.com/en/search-jobs/careers'],
        'url': 'https://careers.l3harris.com/en/search-jobs',
        'evidence': 'https://careers.l3harris.com/en/search-jobs/careers',
    },
    'COMP-0107': {
        'company': 'Silvus Technologies', 'ats': 'Greenhouse',
        'expected_url': '',
        'expected_urls': ['https://silvustechnologies.com/about/careers/'],
        'url': 'https://job-boards.greenhouse.io/silvus',
        'evidence': 'https://silvustechnologies.com/about/careers/ links the public Silvus opportunities board.',
    },
    'COMP-0130': {
        'company': 'Motorola Solutions', 'ats': 'Workday',
        'expected_url': '',
        'expected_urls': ['https://www.motorolasolutions.com/en_us/about/careers.html'],
        'url': 'https://motorolasolutions.wd5.myworkdayjobs.com/Careers',
        'evidence': 'https://www.motorolasolutions.com/en_us/about/careers.html',
    },
})

# Employer-scoped routes for the first twenty companies in the next
# communications/defence integration batch.  Browser entries intentionally
# retain the official careers page as the source: their portals are rendered
# or email-driven and must fail closed until the browser adapter can verify a
# complete public inventory.  The shared ATS entries use the public board
# endpoint so the generic provider adapters can be exercised directly.
REPAIRS.update({
    'COMP-0015': {'company': 'Fuse Integration', 'ats': 'Workable',
                  'expected_url': 'https://www.fuseintegration.com/careers/',
                  'url': 'https://apply.workable.com/fuse-integration/',
                  'evidence': 'Official Fuse open-positions page embeds this Workable board'},
    'COMP-0039': {'company': 'Mission Solutions Group', 'ats': 'Browser',
                  'expected_url': 'https://www.msgcorp.com/careers/',
                  'url': 'https://www.msgcorp.com/careers/',
                  'evidence': 'Official Mission Solutions Group careers page; ADP portal requires browser verification'},
    'COMP-0040': {'company': 'Klas Government', 'ats': 'Browser',
                  'expected_url': 'https://www.klasgov.com/careers/',
                  'expected_urls': ['https://www.klasgroup.com/',
                                    'https://www.klasgroup.com/careers/',
                                    'https://www.klasgov.com/'],
                  'url': 'https://www.klasgroup.com/',
                  'evidence': ('Official Klas/Voyager corporate site. Its current public navigation exposes no Careers or Jobs route; '
                               'Anduril parent-board listings are not imported without a Klas-specific scope selector.')},
    'COMP-0042': {'company': 'BlackTree Technology', 'ats': 'BlackTree careers',
                  'expected_url': 'https://blacktree.com.au/careers/',
                  'url': 'https://blacktree.com.au/careers/',
                  'evidence': 'Official careers page lists its three in-demand positions'},
    'COMP-0043': {'company': 'Digital Force Technologies', 'ats': 'Browser',
                  'expected_url': 'https://www.digitalforcetech.com/company/careers/',
                  'url': 'https://www.digitalforcetech.com/company/careers/',
                  'evidence': 'Official Digital Force Technologies careers page'},
    'COMP-0045': {'company': 'PAR Government', 'ats': 'Browser',
                  'expected_url': 'https://pargovernment.com/careers/',
                  'url': 'https://pargovernment.com/careers/',
                  'evidence': 'Official PAR Government careers page; shared parent board requires browser scope verification'},
    'COMP-0048': {'company': 'AMERGINT Technologies', 'ats': 'Browser',
                  'expected_url': 'https://amergint.com/careers/',
                  'url': 'https://amergint.com/careers/',
                  'evidence': 'Official AMERGINT Technologies careers page'},
    'COMP-0061': {'company': 'Picogrid', 'ats': 'Ashby',
                  'expected_url': 'https://picogrid.com/careers',
                  'url': 'https://api.ashbyhq.com/posting-api/job-board/picogrid?includeCompensation=true',
                  'evidence': 'Official Picogrid careers page links its Ashby board'},
    'COMP-0062': {'company': 'Sempre', 'ats': 'SEMPRE careers',
                  'expected_url': 'https://sempre.ai/careers',
                  'url': 'https://sempre.ai/careers',
                  'evidence': 'Official careers page explicitly reports no current openings'},
    'COMP-0072': {'company': 'General Atomics Aeronautical Systems', 'ats': 'BrassRing',
                  'expected_url': 'BrassRing (shared parent board)',
                  'url': 'https://sjobs.brassring.com/TGNewUI/Search/Home/Home?partnerid=25539&siteid=5313',
                  'evidence': 'Official General Atomics careers page labels this scoped board for GA-ASI'},
    'COMP-0088': {'company': 'Textron Systems', 'ats': 'Taleo',
                  'expected_url': 'https://www.textronsystems.com/careers',
                  'url': 'https://www.textronsystems.com/careers/apply-today',
                  'evidence': 'Official Textron Systems careers page links its employer-scoped Taleo mirror'},
    'COMP-0113': {'company': 'Rajant Corporation', 'ats': 'Browser',
                  'expected_url': 'https://rajant.com/about/careers/',
                  'url': 'https://rajant.com/about/careers/',
                  'evidence': 'Official Rajant careers page publishes current openings'},
    'COMP-0114': {'company': 'Mobilicom', 'ats': 'Mobilicom careers',
                  'expected_url': 'https://mobilicom.com/careers/',
                  'url': 'https://mobilicom.com/careers/',
                  'evidence': 'Official Mobilicom careers page and first-party WordPress RSS feed expose the complete 3-role inventory'},
    'COMP-0118': {'company': 'Hughes Network Systems', 'ats': 'Browser',
                  'expected_url': 'https://www.hughes.com/careers',
                  'url': 'https://www.hughes.com/careers',
                  'evidence': 'Official Hughes careers page; parent EchoStar inventory requires employer scope verification'},
    'COMP-0123': {'company': 'Gilat Satellite Networks', 'ats': 'Comeet',
                  'expected_url': 'https://www.gilat.com/career/',
                  'url': 'https://www.comeet.com/jobs/Gilat/39.005',
                  'evidence': 'Official Gilat career page embeds the employer-scoped Comeet board (UID 39.005)'},
    'COMP-0128': {'company': 'Aethercomm', 'ats': 'Browser',
                  'expected_url': 'https://www.aethercomm.com/careers/',
                  'url': 'https://www.aethercomm.com/careers/',
                  'evidence': 'Official Aethercomm careers page; shared parent board requires browser scope verification'},
    'COMP-0137': {'company': 'Cambium Networks', 'ats': 'Lever',
                  'expected_url': 'https://www.cambiumnetworks.com/about-cambium/careers/',
                  'url': 'https://jobs.lever.co/cambiumnetworks',
                  'evidence': 'Official Cambium careers page links its public Lever board'},
    'COMP-0140': {'company': 'Cradlepoint', 'ats': 'Eightfold',
                  'expected_url': 'https://cradlepoint.com/company/careers/',
                  'url': 'https://cradlepoint.eightfold.ai/careers',
                  'evidence': 'Official Cradlepoint careers page uses the Ericsson/Cradlepoint Eightfold portal'},
    'COMP-0141': {'company': 'Digi International', 'ats': 'Browser',
                  'expected_url': 'https://www.digi.com/company/careers',
                  'url': 'https://www.digi.com/company/careers',
                  'evidence': 'Official Digi International careers page'},
    'COMP-0149': {'company': 'Peplink', 'ats': 'Browser',
                  'expected_url': 'https://www.peplink.com/company/career/',
                  'url': 'https://www.peplink.com/company/career/',
                  'evidence': 'Official Peplink careers page publishes employer-managed opportunities'},
})


REPAIRS.update({
    'COMP-0141': {
        'company': 'Digi International',
        'ats': 'UKG / UltiPro',
        'expected_url': 'https://www.digi.com/company/careers',
        'url': 'https://recruiting2.ultipro.com/DIG1008DIGI/JobBoard/bf7d79dc-5bb9-447e-be77-bc5713185792',
        'evidence': 'Official Digi International careers page links Current Job Listings at careers.digi.com, which resolves to Digi\'s employer-scoped UKG Pro board.'
    },
    'COMP-0512': {'company': 'Tarana Wireless', 'ats': 'JazzHR',
                  'expected_url': 'https://taranawireless.com/careers/',
                  'url': 'https://taranawireless.applytojob.com/',
                  'evidence': 'https://taranawireless.com/careers/ lists jobs linking to taranawireless.applytojob.com'},
    'COMP-0516': {'company': 'Wisk Aero', 'ats': 'Workday',
                  'expected_url': 'https://wisk.aero/careers',
                  'url': 'https://wisk.wd108.myworkdayjobs.com/Wisk_Careers',
                  'evidence': 'https://wisk.aero/careers links Open roles to this Workday site'},
    'COMP-0520': {'company': 'Verkada', 'ats': 'Greenhouse',
                  'expected_url': 'https://www.verkada.com/careers/',
                  'url': 'https://job-boards.greenhouse.io/verkada',
                  'evidence': 'Verkada candidate policy lists Greenhouse; employer careers page and Greenhouse board list matching Verkada positions.'},
    'COMP-0522': {'company': 'Arista Networks', 'ats': 'SmartRecruiters',
                  'expected_url': 'https://www.arista.com/en/careers',
                  'url': 'https://careers.smartrecruiters.com/AristaNetworks',
                  'evidence': 'Arista subprocessor list identifies SmartRecruiters for recruiting; branded board matches Arista careers page.'},
})

# First 34 companies in the October 2026 next-100 integration pass. These
# entries are employer-scoped and fail closed for browser-only/shared boards.
REPAIRS.update({
    'COMP-0281': {'company': 'Blues', 'ats': 'Browser',
                  'expected_url': 'https://blues.com/bluescareers/',
                  'expected_urls': ['https://www.blues.io/careers', 'https://www.blues.io/careers/', 'https://blues.com/bluescareers', 'https://blues.com/bluescareers/'],
                  'url': 'https://blues.com/bluescareers/',
                  'evidence': 'Official Blues careers page; its Open Positions section directs candidates to LinkedIn, with no employer-scoped ATS exposed.'},
    'COMP-0287': {'company': 'One Stop Systems', 'ats': 'Shopify', 'expected_url': 'https://onestopsystems.com/pages/open-positions', 'expected_urls': ['https://onestopsystems.com/careers/', 'https://onestopsystems.com/pages/open-positions'], 'url': 'https://onestopsystems.com/pages/open-positions', 'evidence': 'Official One Stop Systems Shopify open-positions page exposes seven structural job pages.'},
    'COMP-0293': {'company': 'Carbyne', 'ats': 'Greenhouse',
                  'expected_url': 'https://www.carbyne.com/careers/',
                  'expected_urls': ['https://carbyne.com/company/life-at-carbyne/',
                                    'https://carbyne.com/company/life-at-carbyne',
                                    'https://www.axon.com/careers',
                                    'https://www.axon.com/careers/'],
                  'url': 'https://boards-api.greenhouse.io/v1/boards/axon/jobs?content=true',
                  'evidence': 'Official Carbyne careers page links into Axon 911; the official Axon Greenhouse board exposes the structured Carbyne department partition.'},
    'COMP-0295': {'company': 'Getac', 'ats': 'Browser', 'expected_url': 'https://www.getac.com/us/company/careers/', 'url': 'https://www.getac.com/us/company/careers/', 'evidence': 'Official Getac US careers page.'},
    'COMP-0296': {'company': 'Panasonic Connect', 'ats': 'Jibe', 'expected_url': 'https://careers.na.panasonic.com/connect', 'url': 'https://careers.na.panasonic.com/connect', 'evidence': 'Official Panasonic Connect career center exposes a public Jibe API with employer tags for PCONA and PSG.'},
    'COMP-0301': {'company': 'JMP Quick Technology', 'ats': 'iCIMS', 'expected_url': 'https://jmp.com/careers/', 'url': 'https://jmp-sas.icims.com/jobs/search?ss=1', 'evidence': 'JMP careers page links the public JMP SAS iCIMS board; live adapter validation retrieved two complete postings.'},
    'COMP-0302': {'company': 'Deployable Technologies', 'ats': 'Deployable Technologies careers', 'expected_url': 'https://deployabletechnologies.com/careers/', 'expected_urls': ['https://deployabletechnologies.com/careers'], 'url': 'https://deployabletechnologies.com/careers/', 'evidence': 'Official Deployable Technologies Job Manager inventory; expired records are excluded and active records require full details.'},
    'COMP-0303': {'company': 'Norseman Defense Technologies', 'ats': 'LinkedIn Jobs', 'expected_url': 'https://www.linkedin.com/company/norseman-defense-technologies/jobs/', 'url': 'https://www.linkedin.com/company/norseman-defense-technologies/jobs/', 'evidence': 'Employer LinkedIn jobs page; LinkedIn requires browser access.'},
    'COMP-0304': {'company': 'Cornet Technology, Inc.', 'ats': 'Browser', 'expected_url': 'https://www.cornet.com/careers/', 'url': 'https://www.cornet.com/careers/', 'evidence': 'Official Cornet Technology careers page.'},
    'COMP-0307': {'company': 'iGov', 'ats': 'isolved', 'expected_url': 'https://www.igov.com/careers/', 'url': 'https://igov.isolvedhire.com/iframe/mobile', 'evidence': 'Official iGov careers page embeds the isolved public jobs board; it currently states there are no job openings.'},
    'COMP-0308': {'company': 'Telos Corporation', 'ats': 'HRsmart', 'expected_url': 'https://www.telos.com/careers', 'expected_urls': ['https://www.telos.com/careers', 'https://www.telos.com/careers/'], 'url': 'https://telos.hua.hrsmart.com/hr/ats/JobSearch/index', 'evidence': 'Official Telos careers page links the public HRsmart Career Search Engine; verified 16-job View All inventory and full detail pages.'},
    'COMP-0310': {
        'company': 'Kägwerks',
        'ats': 'Browser',
        'expected_url': 'https://kagwerks.com/careers/',
        'expected_urls': [
            'https://kagwerks.com/',
            'https://www.kagwerks.com/',
            'https://www.kaegwerks.com/careers/',
        ],
        'url': 'https://kagwerks.com/careers/',
        'evidence': 'Official Kägwerks careers route; the company website is identified as kagwerks.com and its public careers page is browser-only.'
    },
    'COMP-0321': {'company': 'Grex Defense', 'ats': 'Browser', 'expected_url': 'https://grexdefense.com/careers/', 'expected_urls': ['https://grexdefense.com/careers', 'https://grexdefense.com/careers/'], 'url': 'https://grexdefense.com/careers', 'evidence': 'Official Grex Defense static careers page exposes exactly five current roles.'},
    'COMP-0322': {'company': 'Celaris Industries', 'ats': 'Browser',
                  'expected_url': 'https://www.celaris.us/careers/',
                  'expected_urls': ['https://www.celaris.us/careers',
                                    'https://celaris.us/careers/',
                                    'https://celaris.us/careers'],
                  'url': 'https://www.celaris.us/careers/',
                  'evidence': 'KKI parent site links Celaris Industries at celaris.us; the company careers route is browser-only.'},
    'COMP-0323': {'company': 'Surtr Defense Systems', 'ats': 'Y Combinator', 'expected_url': 'https://www.ycombinator.com/companies/surtr-defense-systems/jobs', 'url': 'https://www.ycombinator.com/companies/surtr-defense-systems/jobs', 'evidence': 'Y Combinator company jobs page; public inventory requires browser access.'},
    'COMP-0325': {'company': 'RADD', 'ats': 'RADD static careers', 'expected_url': 'https://radd.tech/', 'expected_urls': ['https://radd.tech/', 'https://radd-co.com/'], 'url': 'https://radd-co.com/', 'evidence': 'Official RADD sitemap publishes three first-party open-role pages with full descriptions.'},
    'COMP-0328': {'company': 'Exyn Technologies', 'ats': 'Exyn careers', 'expected_url': 'https://www.exyn.com/about/careers', 'url': 'https://www.exyn.com/about/careers', 'evidence': 'Official Exyn careers page embeds two current full open-position descriptions.'},
    'COMP-0330': {'company': 'TDK Trusted Positioning', 'ats': 'TDK Trusted Positioning careers', 'expected_url': 'https://trustedpositioning.tdk.com/careers', 'url': 'https://trustedpositioning.tdk.com/careers', 'evidence': 'Official TDK Trusted Positioning careers page; generic TDK resume invitations are excluded from inventory.'},
    'COMP-0333': {'company': 'CymSTAR', 'ats': 'Browser', 'expected_url': 'https://cymstar.com/careers/', 'url': 'https://cymstar.com/careers/', 'evidence': 'Official CymSTAR careers page.'},
    'COMP-0336': {'company': 'Advanced Simulation Technology inc. (ASTi)', 'ats': 'ASTi careers', 'expected_url': 'https://www.asti-usa.com/careers/', 'expected_urls': ['https://www.asti-usa.com/careers/', 'https://www.asti-usa.com/jobs/index.html'], 'url': 'https://www.asti-usa.com/jobs/positions.html', 'evidence': 'Official ASTi careers page links to two full available positions.'},
    'COMP-0338': {'company': 'Vertex Solutions', 'ats': 'Browser', 'expected_url': 'https://vertexsolutions.com/careers/', 'url': 'https://vertexsolutions.com/careers/', 'evidence': 'Official Vertex Solutions careers page.'},
    'COMP-0347': {'company': 'Ocean Aero', 'ats': 'Browser',
                  'expected_url': 'https://www.oceanaero.com/careers/',
                  'expected_urls': ['https://www.oceanaero.com/careers/',
                                    'https://www.oceanaero.com/careers',
                                    'https://oceanaero.com/careers/',
                                    'https://oceanaero.com/careers'],
                  'url': 'https://www.oceanaero.com/careers/',
                  'evidence': 'Official Ocean Aero careers page; it exposes LinkedIn and Indeed application links, with no employer-scoped ATS board.'},
    'COMP-0348': {'company': 'VideoRay', 'ats': 'Workday (shared parent board)', 'expected_url': 'https://videoray.com/about-us/careers/', 'expected_urls': ['https://videoray.com/about-us/careers/', 'https://www.videoray.com/careers/'], 'url': 'https://avav.wd1.myworkdayjobs.com/en-US/AVAV?q=VideoRay', 'evidence': 'Official VideoRay careers page directs applicants to AV careers; AVAV Workday employer search explicitly scopes the parent board to VideoRay.'},
    'COMP-0356': {'company': 'Nauticus Robotics', 'ats': 'SmartRecruiters', 'expected_url': 'https://nauticusrobotics.com/careers/', 'url': 'https://careers.smartrecruiters.com/nauticusrobotics', 'evidence': 'Official Nauticus careers page and employer-scoped SmartRecruiters board.'},
    'COMP-0357': {'company': 'Exail', 'ats': 'Cegid HR', 'expected_url': 'https://www.exail.com/careers', 'url': 'https://jobs.exail.com/en/annonces', 'evidence': 'Official Exail careers page links its employer-scoped Cegid HR (DigitalRecruiters) board.'},
    'COMP-0362': {'company': 'ATLAS Space Operations', 'ats': 'ATLAS Space careers', 'expected_url': 'https://atlasspace.com/careers/', 'expected_urls': ['https://atlasspace.com/careers', 'https://www.atlas.space/careers', 'https://www.atlas.space/careers/'], 'url': 'https://atlasspace.com/careers/', 'evidence': 'Official ATLAS Space Operations careers page publishes a validated no-current-openings state and dynamically linked first-party role pages.'},
    'COMP-0363': {'company': 'RBC Signals', 'ats': 'Browser', 'expected_url': 'https://rbcsignals.com/careers/', 'url': 'https://rbcsignals.com/careers/', 'evidence': 'Official RBC Signals careers page.'},
    'COMP-0378': {'company': 'Redwire', 'ats': 'Redwire careers (Space + Defense Tech)', 'expected_url': 'https://redwirespace.com/careers/', 'expected_urls': ['https://rdw.com/careers/', 'https://careers.rdw.com/'], 'url': 'https://careers.rdw.com/jobs/search', 'evidence': 'Official Redwire Space Clinch board plus the official Redwire Defense Tech Jobvite board; both source sets are required for completion.'},
    'COMP-0384': {'company': 'Loft Orbital', 'ats': 'Lever', 'expected_url': 'https://loftorbital.com/careers/', 'url': 'https://api.lever.co/v0/postings/loftorbital', 'evidence': 'Official Loft careers page states Lever is its talent management system.'},
    'COMP-0391': {'company': 'DSI Innovations', 'ats': 'DSI Innovations careers', 'expected_url': 'https://dsiinnovations.com/employment-opportunities/', 'expected_urls': ['https://www.dsiinnovations.com/employment-opportunities/'], 'url': 'https://dsiinnovations.com/employment-opportunities/', 'evidence': 'Official DSI Innovations employment page publishes three current first-party role descriptions and application routes.'},
    'COMP-0454': {'company': 'MissionEdge Technologies', 'ats': 'MissionEdge Technologies careers', 'expected_url': 'https://missionedgetechnologies.com/careers/', 'url': 'https://missionedgetechnologies.com/careers/', 'evidence': 'Official MissionEdge careers page links the employer-scoped bringtheedge.tech role pages.'},
    'COMP-0403': {'company': 'South Shore Controls', 'ats': 'South Shore Controls careers', 'expected_url': 'https://southshorecontrols.com/career-opportunities/', 'expected_urls': ['https://southshorecontrols.com/career-opportunities'], 'url': 'https://southshorecontrols.com/career-opportunities/', 'evidence': 'Official South Shore careers listing publishes the current first-party role set and full detail bodies.'},
})



# Robotics, positioning, and industrial IoT companies selected for the
# October 2026 next-59 integration pass. Entries are employer-scoped and
# intentionally fail closed to the browser fallback when no stable public API
# has been verified.
REPAIRS.update({
    'COMP-0239': {'company': 'John Deere', 'ats': 'SuccessFactors', 'expected_url': 'https://www.deere.com/en/our-company/careers/', 'expected_urls': ['https://jobs.deere.com/eightfold/', 'https://jobs.deere.com/search/?q=&sortColumn=referencedate&sortDirection=desc', 'https://jobs.deere.com/successfactors/search/?q=&locationsearch=', 'https://www.deere.com/en/our-company/careers/', 'https://www.deere.com/en/our-company/careers'], 'url': 'https://jobs.deere.com/search/?q=&sortColumn=referencedate&sortDirection=desc', 'evidence': 'Official John Deere careers page and the complete 345-job SuccessFactors search board.'},
    'COMP-0242': {'company': 'ABB Robotics', 'ats': 'Phenom', 'expected_url': 'https://careers.abb/global/en/', 'expected_urls': ['https://careers.abb/global/en/', 'https://global.abb/group/en/careers'], 'url': 'https://careers.abb/global/en/search-results', 'evidence': 'Official ABB Careers Phenom search-results portal; live public inventory rendered 2,042 postings on 2026-11-01.'},
    'COMP-0243': {'company': 'FANUC America', 'ats': 'ADP MyJobs', 'expected_url': 'https://www.fanucamerica.com/careers', 'expected_urls': ['https://www.fanucamerica.com/careers', 'https://www.fanucamerica.com/careers/'], 'url': 'https://myjobs.adp.com/fanuc', 'evidence': 'Official FANUC America careers page links the company-specific ADP MyJobs board; 54 public requisitions verified.'},
    'COMP-0245': {'company': 'Universal Robots', 'ats': 'SuccessFactors', 'expected_url': 'https://www.universal-robots.com/about-us/careers/', 'expected_urls': ['https://www.universal-robots.com/about-us/careers/', 'https://www.universal-robots.com/about-us/careers'], 'url': 'https://jobs.teradyne.com/Universal-Robots/search/?q=&sortColumn=referencedate&sortDirection=desc', 'evidence': 'Official Universal Robots careers page links exact company-scoped Teradyne SuccessFactors route; 44 full jobs verified.'},
    'COMP-0247': {'company': 'Omron Automation', 'ats': 'OMRON IAB regional manifest', 'expected_url': 'https://automation.omron.com/en/us/careers/', 'expected_urls': ['https://careers.omron.com/content/Job-Opportunities/?locale=en_US', 'https://careers.omron.com/viewalljobs/'], 'url': 'https://careers.omron.com/content/Job-Opportunities/?locale=en_US', 'evidence': 'Official OMRON global careers manifest: ADP Americas, IAB-filtered SuccessFactors Asia Pacific/EMEA, and official Japan/Greater China handoffs.'},
    'COMP-0250': {'company': 'JR Automation', 'ats': 'Hitachi Careers (JR Automation)', 'expected_url': 'https://www.jrautomation.com/careers', 'expected_urls': ['https://www.jrautomation.com/careers', 'https://www.jrautomation.com/careers/'], 'url': 'https://careers.hitachi.com/jobs?filter%5Bbrand%5D%5B0%5D=JR%20Automation', 'evidence': 'Official JR Automation careers page links the Hitachi Careers board with an exact JR Automation brand filter; 64 full postings verified.'},
    'COMP-0253': {'company': 'Septentrio', 'ats': 'Trakstar Hire', 'expected_url': 'https://www.septentrio.com/en/careers', 'expected_urls': ['https://www.septentrio.com/en/careers', 'https://www.septentrio.com/careers', 'https://jobsatseptentrio.hire.trakstar.com/'], 'url': 'https://jobsatseptentrio.hire.trakstar.com/jobs', 'evidence': 'Official Septentrio careers listings on its Trakstar Hire board.'},
    'COMP-0254': {'company': 'Trimble', 'ats': 'Browser', 'expected_url': 'https://www.trimble.com/en/careers', 'expected_urls': ['https://www.trimble.com/en/careers', 'https://trimblecareers.trimble.com/jobs'], 'url': 'https://trimblecareers.trimble.com/jobs', 'evidence': 'Official Trimble careers portal.'},
    'COMP-0255': {'company': 'Hexagon Autonomy & Positioning', 'ats': 'iCIMS', 'expected_url': 'https://careers.hexagonpositioning.com/join-us', 'expected_urls': ['https://careers.hexagonpositioning.com/join-us', 'https://hexagonpositioning.com/careers', 'https://hexagon.com/about/careers'], 'url': 'https://careers-hexagonpositioning.icims.com/jobs/search', 'evidence': 'Official Hexagon Autonomy & Positioning careers page and employer iCIMS board.'},
    'COMP-0257': {'company': 'u-blox', 'ats': 'Salesforce-hosted recruiting', 'expected_url': 'https://www.u-blox.com/en/job-openings', 'url': 'https://www.u-blox.com/en/job-openings', 'evidence': 'Official u-blox job-openings page; pinned Salesforce public inventory adapter.'},
    'COMP-0258': {'company': 'VectorNav Technologies', 'ats': 'Workable', 'expected_url': 'https://www.vectornav.com/about/careers', 'expected_urls': ['https://www.vectornav.com/about/careers', 'https://www.vectornav.com/about/careers/', 'https://www.vectornav.com/careers'], 'url': 'https://apply.workable.com/vectornav/', 'evidence': 'Official VectorNav careers page embeds Workable account 381771; current public inventory has one full posting.'},
    'COMP-0260': {'company': 'Advanced Navigation', 'ats': 'Rippling', 'expected_url': 'https://www.advancednavigation.com/careers/', 'url': 'https://ats.rippling.com/advanced-navigation/jobs', 'evidence': 'Official employer job-board embed.'},
    'COMP-0261': {'company': 'SBG Systems', 'ats': 'Teamtailor', 'expected_url': 'https://career.sbg-systems.com/', 'url': 'https://career.sbg-systems.com/jobs', 'evidence': 'Official SBG Systems Teamtailor jobs board.'},
    'COMP-0262': {'company': 'KVH Industries', 'ats': 'iCIMS composite', 'expected_url': 'https://www.kvh.com/about/careers/', 'expected_urls': ['https://www.kvh.com/careers', 'https://www.kvh.com/about/careers', 'https://www.kvh.com/about/careers/'], 'url': 'https://careers-kvh.icims.com/jobs/search?in_iframe=1', 'evidence': 'Official KVH careers page links the two employer-scoped US and international iCIMS boards.'},
    'COMP-0265': {'company': 'Psionic', 'ats': 'Browser', 'expected_url': 'https://www.psionic.ai/careers', 'url': 'https://www.psionic.ai/careers', 'evidence': 'Official Psionic careers page; shared ATS not yet established.'},
    'COMP-0272': {'company': 'SICK', 'ats': 'SuccessFactors', 'expected_url': 'https://sick.com/us/en/careers', 'expected_urls': ['https://sick.com/us/en/careers', 'https://www.sick.com/us/en/careers'], 'url': 'https://jobs.sick.com/usa?locale=en_US', 'evidence': 'Official SICK US careers page links the employer-scoped SICK SuccessFactors USA board.'},
    'COMP-0274': {'company': 'Particle', 'ats': 'Particle UKG', 'expected_url': 'https://www.particle.io/careers/', 'url': 'https://recruiting2.ultipro.com/DIG1008DIGI/JobBoard/bf7d79dc-5bb9-447e-be77-bc5713185792', 'evidence': 'Particle official careers page now chains to Digi after the acquisition; Digi official careers links the employer-scoped UKG board. Particle roles are attributed only by structured employer/brand fields or the documented Particle-by-Digi legal-entity wording. Legacy Rippling 404 is migration evidence, not zero inventory.'},
    'COMP-0237': {'company': 'Bonsai Robotics', 'ats': 'Rippling',
                  'expected_url': 'https://bonsairobotics.ai/careers/',
                  'expected_urls': ['https://bonsairobotics.ai/careers',
                                    'https://www.bonsairobotics.ai/careers/'],
                  'url': 'https://ats.rippling.com/bonsairoboticsmain/jobs',
                  'evidence': 'Official Bonsai Robotics careers page and company-specific Rippling tenant bonsairoboticsmain.'},
    'COMP-0275': {'company': 'ClearBlade', 'ats': 'ClearBlade careers', 'expected_url': 'https://www.clearblade.com/company/careers', 'expected_urls': ['https://www.clearblade.com/careers', 'https://www.clearblade.com/company/careers'], 'url': 'https://www.clearblade.com/company/careers', 'evidence': 'Official ClearBlade Webflow careers page with employer-scoped published role cards.'},
    'COMP-0277': {'company': 'Losant', 'ats': 'Browser', 'expected_url': 'https://www.losant.com/careers', 'url': 'https://www.losant.com/careers', 'evidence': 'Official Losant careers page.'},
})

# Employer-scoped routes for companies 35–67 of the October 2026 100-company
# integration batch. Stable ATS boards use their public endpoints; companies
# whose portals are rendered, shared, or direct-contact are pinned to the
# official careers page so the browser/manual fallback can fail closed.
REPAIRS.update({
    'COMP-0311': {'company': 'T2S Solutions', 'ats': 'ClearCompany',
                  'expected_url': 'https://t2s-solutions.hrmdirect.com/employment/job-openings.php?frameborder=0&search=true',
                  'expected_urls': ['https://t2s-solutions.hrmdirect.com/employment/job-openings.php?search=true',
                                    'https://apply.clearcompany.com/t2s-solutions?noheader=False'],
                  'url': 'https://careers-api.clearcompany.com/v1/366df4d7-cb40-1096-8cdb-1f53109453cf',
                  'evidence': 'Official T2S Solutions source redirects to the ClearCompany T2S career site; verified employer-scoped ClearCompany API returns the complete 15-posting inventory.'},
    'COMP-0397': {'company': 'Hallam-ICS', 'ats': 'SaaShr', 'expected_url': 'https://www.hallam-ics.com/careers', 'url': 'https://secure7.saashr.com/ta/6211585.careers?CareersSearch=&career_portal_id=4915719&ein_id=118982210&lang=en-US', 'evidence': 'Official Hallam-ICS careers page links its company-specific UKG Pro Workforce Ready (SaaShr) career portal.'},
    'COMP-0401': {'company': 'Polytron', 'ats': 'Polytron careers', 'expected_url': 'https://polytron.com/careers/', 'url': 'https://polytron.com/careers/', 'evidence': 'Official Polytron careers page and linked Application Engineer job-description PDF.'},
    'COMP-0406': {'company': 'Federated Wireless', 'ats': 'ADP', 'expected_url': 'https://federatedwireless.ai/about/', 'expected_urls': ['https://federatedwireless.ai/about/', 'https://www.federatedwireless.com/careers/'], 'url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?ccId=19000101_000001&cid=922ca7fd-dabc-4d02-a6e0-336d96392d9a&lang=en_US', 'evidence': 'Official Federated Wireless careers link resolves to its company-scoped ADP Workforce Now board; live public inventory exposes 2 full postings.'},
    'COMP-0408': {'company': 'Baicells', 'ats': 'Browser', 'expected_url': 'https://www.baicells.com/careers', 'url': 'https://www.baicells.com/careers', 'evidence': 'Official Baicells careers page; ATS not exposed in the public HTML.'},
    'COMP-0411': {'company': 'Airspan Networks', 'ats': 'Browser', 'expected_url': 'https://airspan.com/careers/airspan-careers/', 'url': 'https://airspan.com/careers/airspan-careers/', 'evidence': 'Official Airspan careers page; browser-only inventory.'},
    'COMP-0419': {'company': 'Mission Secure', 'ats': 'Browser', 'expected_url': 'https://careers.servicenow.com/', 'url': 'https://careers.servicenow.com/', 'evidence': 'Official ServiceNow careers portal for Mission Secure; shared parent scope requires browser verification.'},
    'COMP-0422': {'company': 'Systel', 'ats': 'JazzHR', 'expected_url': 'https://systelusa.com/systel-careers/', 'url': 'https://systelusa.applytojob.com/apply', 'evidence': 'Official Systel careers page embeds the Systel Inc JazzHR board; its public board exposes the complete opening list and public detail pages.'},
    'COMP-0423': {'company': 'Abaco Systems', 'ats': 'SuccessFactors', 'expected_url': 'https://abaco.com/careers', 'expected_urls': ['https://www.abaco.com/Careers/Careers'], 'url': 'https://jobs.ametek.com/go/Abaco/8908500/?q=&sortColumn=referencedate&sortDirection=desc', 'evidence': 'Official Abaco careers route links the Abaco-only AMETEK SuccessFactors board; the public board currently exposes 23 unique postings.'},
    'COMP-0424': {'company': 'WOLF Advanced Technology', 'ats': 'Browser', 'expected_url': 'https://www.wolfadvancedtechnology.com/careers', 'url': 'https://www.wolfadvancedtechnology.com/careers', 'evidence': 'Official WOLF Advanced Technology careers page; ATS not exposed in the public HTML.'},
    'COMP-0425': {'company': 'Elma Electronic', 'ats': 'Applicant Manager', 'expected_url': 'https://www.elma.com/en/about/careers', 'url': 'https://theapplicantmanager.com/careers?co=e1', 'evidence': 'Official Elma Electronic careers page links the employer-scoped Applicant Manager board; stable pos detail URLs and full public job pages.'},
    'COMP-0428': {'company': 'Aitech Systems', 'ats': 'Browser', 'expected_url': 'https://aitechsystems.com/careers/', 'url': 'https://aitechsystems.com/careers/', 'evidence': 'Official Aitech Systems careers page; ATS not exposed in the public HTML.'},
    'COMP-0430': {'company': 'CP Technologies', 'ats': 'Direct inquiry', 'expected_url': 'https://cpnorthamerica.com/our-company/careers/', 'url': 'https://cpnorthamerica.com/our-company/careers/', 'evidence': 'Official CP Technologies careers page directs applicants to direct inquiry.'},
    'COMP-0436': {'company': 'Honeywell Aerospace Technologies', 'ats': 'Oracle Recruiting Cloud', 'expected_url': 'https://icfcjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/Aerospace/jobs', 'url': 'https://icfcjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/Aerospace/jobs', 'evidence': 'Official Honeywell Aerospace Oracle Candidate Experience board.'},
    'COMP-0444': {'company': 'JT4', 'ats': 'ADP MyJobs', 'expected_url': 'https://www.jt4llc.com/careers/', 'url': 'https://myjobs.adp.com/jt4currentopeningscx3', 'evidence': 'Official JT4 careers page links the employer-specific ADP MyJobs board; the public board reports 175 JT4 postings with full detail pages.'},
    'COMP-0447': {'company': 'DCS Corporation', 'ats': 'Taleo TBE', 'expected_url': 'https://careers.dcscorp.com/', 'url': 'https://phh.tbe.taleo.net/phh04/ats/careers/v2/jobSearch?act=redirectCwsV2&cws=37&org=DCSCORP2', 'evidence': 'Official DCS Corporation careers portal links the employer-scoped Oracle Taleo Business Edition board.'},
    'COMP-0449': {'company': 'IERUS Technologies', 'ats': 'JobScore', 'expected_url': 'https://ierustech.com/careers/open-positions/', 'url': 'https://hire.jobscore.com/jobs/ierustechnologiesinc/feed.atom', 'evidence': 'Official IERUS Technologies open-positions page embeds the employer-scoped JobScore widget/feed for ierustechnologiesinc; the feed publishes full public descriptions.'},
    'COMP-0453': {'company': 'Tactical Edge', 'ats': 'Browser', 'expected_url': 'https://www.tacticaledge.us/careers/', 'url': 'https://www.tacticaledge.us/careers/', 'evidence': 'Official Tactical Edge careers page; ATS not exposed in the public HTML.'},
    'COMP-0461': {'company': 'JANUS Research Group', 'ats': 'ClearCompany', 'expected_url': 'https://www.janusresearch.com/careers', 'expected_urls': ['https://www.janusresearch.com/careers', 'https://janus.hrmdirect.com/employment/index.php', 'https://janus.hrmdirect.com/employment/job-openings.php?search=true'], 'url': 'https://careers-api.clearcompany.com/v1/8d0c3966-d20e-442b-31ea-4299ad6de662', 'evidence': 'Official JANUS careers page links to the HRDirect/ClearCompany board; verified ClearCompany API returns 23 JANUS Research Group postings.'},
    'COMP-0467': {'company': 'DTC, a Codan Company', 'ats': 'DTC, a Codan Company careers', 'expected_url': 'https://www.dtccodan.com/about/careers/', 'url': 'https://careers.codan.com.au/search/?q=DTC', 'evidence': 'Official DTC/Codan careers page links the Codan public board; the DTC keyword-scoped board returns employer-scoped postings with full public details.'},
    'COMP-0469': {'company': 'Mutualink', 'ats': 'Browser', 'expected_url': '', 'url': 'https://www.mutualink.net/careers/', 'evidence': 'Official Mutualink careers page; browser-only inventory.'},
    'COMP-0475': {'company': 'Mission Critical Partners', 'ats': 'BrightMove', 'expected_url': 'https://www.missioncriticalpartners.com/careers', 'url': 'https://j.brt.mv/ax.do?refresh=true&portalGK=39203', 'evidence': 'Official Mission Critical Partners careers page links its employer-scoped BrightMove portal; the public inventory reports four jobs with stable public detail URLs.'},
    'COMP-0477': {'company': 'Wabtec', 'ats': 'SmartRecruiters Attrax', 'expected_url': 'https://careers.wabtec.com/', 'url': 'https://careers.wabtec.com/jobs', 'evidence': 'Official Wabtec careers portal is powered by SmartRecruiters Attrax and exposes a paginated public inventory.'},
    'COMP-0485': {'company': 'Fox Robotics', 'ats': 'Browser', 'expected_url': 'https://www.symbotic.com/careers/jobs/', 'url': 'https://www.symbotic.com/careers/jobs/', 'evidence': 'Official Symbotic parent careers board; Fox Robotics scope requires browser verification.'},
    'COMP-0486': {'company': 'Haivision', 'ats': 'Haivision', 'expected_url': 'https://www.haivision.com/about/careers/', 'url': 'https://www.haivision.com/about/careers/', 'evidence': 'Official Haivision static careers page exposes exactly four current job detail links.'},
    'COMP-0487': {'company': 'Vislink Technologies', 'ats': 'Browser', 'expected_url': 'https://www.vislink.com/about/careers/', 'url': 'https://www.vislink.com/about/careers/', 'evidence': 'Official Vislink Technologies careers page; browser-only inventory.'},
    'COMP-0492': {'company': 'Southwest Antennas', 'ats': 'Browser', 'expected_url': 'https://southwestantennas.com/careers-southwest-antennas', 'url': 'https://southwestantennas.com/careers-southwest-antennas', 'evidence': 'Official Southwest Antennas careers page; browser-only inventory.'},
    'COMP-0493': {'company': 'Antenna Research Associates', 'ats': 'Browser', 'expected_url': 'https://ara-inc.com/careers/', 'url': 'https://ara-inc.com/careers/', 'evidence': 'Official Antenna Research Associates careers page; ATS not exposed in the public HTML.'},
    'COMP-0494': {'company': 'Savox Communications', 'ats': 'Savox careers', 'expected_url': 'https://www.savox.com/careers', 'expected_urls': ['https://www.savox.com/careers/'], 'url': 'https://www.savox.com/careers', 'evidence': 'Official Savox careers page links two active employer-scoped Teamtailor postings with full public descriptions.'},
    'COMP-0501': {'company': 'Reliable Robotics', 'ats': 'Ashby', 'expected_url': 'https://reliable.co/careers', 'url': 'https://jobs.ashbyhq.com/reliable-robotics', 'evidence': 'Official Reliable Robotics careers page links the Ashby jobs board.'},
    'COMP-0506': {'company': 'Scythe Robotics', 'ats': 'Dover careers', 'expected_url': 'https://joinscythe.com/', 'url': 'https://app.dover.com/jobs/scytherobotics', 'evidence': 'Official Scythe Robotics careers page links its dedicated Dover tenant; the tenant renders the employer-scoped inventory and full public detail pages.'},
    'COMP-0512': {'company': 'Tarana Wireless', 'ats': 'JazzHR', 'expected_url': 'https://taranawireless.com/careers/', 'url': 'https://taranawireless.applytojob.com/', 'evidence': 'Official Tarana careers page links its JazzHR board.'},
    'COMP-0516': {'company': 'Wisk Aero', 'ats': 'Workday', 'expected_url': 'https://wisk.aero/careers', 'url': 'https://wisk.wd108.myworkdayjobs.com/Wisk_Careers', 'evidence': 'Official Wisk careers page links its Workday board.'},
    'COMP-0519': {'company': 'Zoox', 'ats': 'Lever', 'expected_url': 'https://jobs.lever.co/zoox', 'expected_urls': ['https://jobs.lever.co/zoox?location=Foster+City%2C+CA'], 'url': 'https://api.lever.co/v0/postings/zoox', 'evidence': 'Official Zoox Lever board; unfiltered employer inventory is required to retrieve all public postings.'},
    'COMP-0520': {'company': 'Verkada', 'ats': 'Greenhouse', 'expected_url': 'https://www.verkada.com/careers/', 'url': 'https://job-boards.greenhouse.io/verkada', 'evidence': 'Official Verkada careers page links the Greenhouse board.'},
})

def repair_source(ats, url, company_id, company):
    entry = REPAIRS.get(company_id)
    if (not entry or not isinstance(company, str) or not isinstance(url, str)
            or company.strip().casefold() not in {
            name.casefold() for name in (entry['company'], *entry.get('company_aliases', []))}
            or url.strip() not in (entry['expected_url'], *entry.get('expected_urls', []))
            # New investigation-first proposals include the original canonical
            # ATS source. Old verified registry entries remain unchanged.
            or ('expected_ats' in entry and (
                not isinstance(ats, str)
                or not isinstance(entry['expected_ats'], str)
                or ats.strip().casefold() != entry['expected_ats'].strip().casefold()
            ))):
        return ats, url, ''
    return entry['ats'], entry['url'], 'Verified company source repair: ' + entry['url'] + '. '


REPAIRS.update({
    'COMP-0363': {
        'company': 'RBC Signals',
        'ats': 'Browser',
        'expected_url': 'https://rbcsignals.com/careers/',
        'expected_urls': [
            'https://rbcsignals.com/careers',
            'https://www.rbcsignals.com/careers/',
            'https://www.rbcsignals.com/careers',
            'https://rbcsignals.com/',
            'https://www.rbcsignals.com/',
        ],
        'url': 'https://rbcsignals.com/',
        'evidence': (
            'Official RBC Signals website. The public site has no employer-scoped '
            'ATS or published careers board; the browser route is pinned to the '
            'official homepage and must fail closed when live access is unavailable.'
        ),
    },
    'COMP-0354': {
        'company': 'XOCEAN',
        'ats': 'Browser',
        'expected_url': 'https://www.xocean.com/careers/',
        'expected_urls': [
            'https://www.xocean.com/careers',
            'https://xocean.com/careers/',
            'https://xocean.com/careers',
        ],
        'url': 'https://www.xocean.com/careers/',
        'evidence': (
            'Official XOCEAN careers page is the canonical source. It exposes '
            'careers@xocean.com and a LinkedIn opportunities link, but no '
            'employer-scoped public ATS inventory; browser validation must fail closed.'
        ),
    },
    'COMP-0469': {
        'company': 'Mutualink',
        'ats': 'ADP',
        'expected_url': 'https://www.mutualink.net/careers/',
        'expected_urls': [
            'https://mutualink.net/careers/',
            'https://mutualinkusa.com/',
        ],
        'url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?cid=62f98b62-0dc2-459c-8cc3-68eb6e41bac4&ccId=19000101_000001&lang=en_US',
        'evidence': 'Official Mutualink careers route redirects to mutualinkusa.com; the official Mutualink USA footer links Join Us to this employer-scoped ADP Workforce Now board.',
    },
    'COMP-0173': {
        'company': 'ModalAI',
        'ats': 'ModalAI careers',
        'expected_url': 'https://modalai.com/careers',
        'expected_urls': [
            'https://www.modalai.com/pages/careers',
            'https://www.modalai.com/pages/careers/',
        ],
        'url': 'https://www.modalai.com/pages/careers',
        'evidence': 'Official ModalAI Shopify careers page; it advertises resume-by-email hiring rather than a public employer-scoped ATS board.',
    },
    'COMP-0174': {
        'company': 'Quantum Systems USA',
        'ats': 'Quantum Systems USA careers',
        'expected_url': 'https://quantum-systems.com/career-at-quantum-systems/',
        'expected_urls': [
            'https://quantum-systems.com/careers/',
            'https://quantum-systems.com/us/jobs-quantum-usa/',
        ],
        'url': 'https://quantum-systems.com/us/jobs-quantum-usa/',
        'evidence': 'Official Quantum Systems USA jobs page; its public WordPress API category 75 exposes the employer-scoped USA job posts.',
    },
    'COMP-0518': {
        'company': 'Nuro', 'ats': 'Greenhouse',
        'expected_url': 'https://www.nuro.ai/careers',
        'expected_urls': ['https://www.nuro.ai/careers/'],
        'url': 'https://boards-api.greenhouse.io/v1/boards/nuro',
        'evidence': 'Nuro official careers page loads /_nuxt/7114896.modern.js, which requests https://boards-api.greenhouse.io/v1/boards/nuro/jobs/?content=true for the complete employer inventory.',
    },
    'COMP-0517': {
        'company': 'Waymo',
        'ats': 'Greenhouse',
        'expected_url': 'https://careers.withwaymo.com/',
        'expected_urls': [
            'https://careers.withwaymo.com',
            'https://careers.withwaymo.com/jobs/search/',
        ],
        'url': 'https://boards-api.greenhouse.io/v1/boards/waymo',
        'evidence': 'Official Waymo careers site links its employer-scoped Greenhouse board; the public Greenhouse API returns the complete Waymo inventory with full descriptions.',
    },
})
REPAIRS.update({
    'COMP-0437': {
        'company': 'Garmin',
        'ats': 'Garmin Jibe',
        'expected_url': 'https://www.garmin.com/pl-PL/careers/',
        'expected_urls': [
            'https://www.garmin.com/en-US/careers/',
            'https://www.garmin.com/en-US/careers',
        ],
        'url': 'https://careers.garmin.com/jobs',
        'evidence': 'Official Garmin careers page links the employer-scoped public Jibe job board; its API publishes 443 full postings.',
    },
})
REPAIRS.update({
    'COMP-0184': {
        'company': 'uAvionix',
        'ats': 'JazzHR',
        'expected_url': 'https://uavionix.com/company/careers/',
        'url': 'https://uavionix.applytojob.com/apply/',
        'evidence': 'Official uAvionix careers links its first-party ApplyToJob board; current board exposes three active postings with full public descriptions.'
    },
})

# CymSTAR's first-party careers page links an employer-scoped ADP Workforce
# Now board.  Keep the exact tenant and career-center identifiers so generic
# ADP pagination/detail validation can enforce the company boundary.
REPAIRS.update({
    'COMP-0333': {
        'company': 'CymSTAR',
        'ats': 'ADP',
        'expected_url': 'https://cymstar.com/careers/',
        'expected_urls': [
            'https://www.cymstar.com/careers',
            'https://www.cymstar.com/careers/',
            'https://www.cymstar.com/careers/career-listing',
        ],
        'url': 'https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html?client=cymstar&ccId=19000101_000001&cid=d1bbed86-b8f3-4234-bd7b-d96e7853d0dc&lang=en_US',
        'evidence': 'Official CymSTAR careers page links the employer-scoped ADP Workforce Now board; saved listing evidence exposes nine stable requisitions.',
    },
})

# Firefly Aerospace COMP-0377: official careers page links the employer-scoped Workday board.
REPAIRS.update({
    'COMP-0377': {
        'company': 'Firefly Aerospace',
        'ats': 'Workday',
        'expected_url': 'https://fireflyspace.com/careers/',
        'expected_urls': ['https://fireflyspace.com/careers'],
        'url': 'https://fireflyspace.wd115.myworkdayjobs.com/Firefly',
        'evidence': 'Official Firefly careers page links its dedicated Workday board; 127 unique JR posting IDs were verified across five pages.'
    },
})

REPAIRS.update({'COMP-0424': {'company': 'WOLF Advanced Technology', 'ats': 'WOLF Scouterecruit', 'expected_url': 'https://www.wolfadvancedtechnology.com/careers', 'expected_urls': ['https://www.wolfadvancedtechnology.com/careers/'], 'url': 'https://wolfadvancedtechnology.scouterecruit.net', 'evidence': 'Official careers page embeds the WOLF Scouterecruit board with 9 stable public postings and full details.'}})

REPAIRS.update({'COMP-0473': {
    'company': 'CentralSquare Technologies',
    'ats': 'CentralSquare HireBridge',
    'expected_url': 'https://www.centralsquare.com/why-centralsquare/careers',
    'expected_urls': ['https://www.centralsquare.com/why-centralsquare/careers/'],
    'url': 'https://recruit.hirebridge.com/v3/Jobs/list.aspx?cid=7724',
    'evidence': 'CentralSquare official careers page links its employer-scoped HireBridge career center; current board publishes 11 job IDs with full public detail pages.'
}})

REPAIRS.update({
    'COMP-0427': {
        'company': 'Annapolis Micro Systems',
        'ats': 'Annapolis Micro careers',
        'expected_url': 'https://www.annapmicro.com/careers-at-annapolis-micro-systems/',
        'expected_urls': ['https://www.annapmicro.com/careers-at-annapolis-micro-systems'],
        'url': 'https://www.annapmicro.com/careers-at-annapolis-micro-systems/',
        'evidence': 'Official careers index and linked career categories publish first-party role pages with full descriptions; enumerate the current set on each scan.',
    },
})

REPAIRS.update({'COMP-0428': {'company': 'Aitech Systems', 'ats': 'Aitech Comeet', 'expected_url': 'https://aitechsystems.com/careers/', 'expected_urls': ['https://aitechsystems.com/careers'], 'url': 'https://aitechsystems.com/careers/', 'evidence': 'Official Aitech careers page exposes 17 stable Comeet role pages across four location indexes with complete public descriptions.'}})

REPAIRS.update({'COMP-0448': {'company': 'HX5', 'ats': 'Taleo TBE v2', 'expected_url': 'https://phe.tbe.taleo.net/phe01/ats/careers/v2/jobSearch?cws=37&org=ACDY28', 'url': 'https://phe.tbe.taleo.net/phe01/ats/careers/v2/jobSearch?cws=37&org=ACDY28', 'evidence': 'Verified HX5 Taleo TBE v2 board org ACDY28/cws 37 publishes 55 positions.'}})

REPAIRS.update({'COMP-0510': {
    'company': 'Avient Corporation',
    'ats': 'Oracle Recruiting',
    'expected_url': 'https://www.avient.com/careers',
    'expected_urls': ['https://www.avient.com/careers', 'https://www.avient.com/careers/'],
    'url': 'https://fa-eqzh-saasfaprod1.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/Avient',
    'evidence': 'Official Avient careers page links the Avient Oracle Candidate Experience site CX_1; two public listing passes verified 212 stable requisitions.'
}})

# Amphenol Aerospace COMP-0490: the official careers page resolves to this
# employer-specific AcquireTM board.  Keep the unfiltered board pinned because
# filtered views omit part of the published cohort.
REPAIRS.update({'COMP-0490': {
    'company': 'Amphenol Aerospace',
    'ats': 'AcquireTM',
    'expected_url': 'https://amphenol-aerospace.acquiretm.com/home.aspx',
    'expected_urls': ['https://www.amphenol-aerospace.com/'],
    'url': 'https://amphenol-aerospace.acquiretm.com/home.aspx',
    'evidence': 'Official Amphenol Aerospace careers source; employer-scoped AcquireTM board with ASP.NET pagination and JSON-LD job details.',
}})

REPAIRS.update({'COMP-0491': {
    'company': 'Fischer Connectors',
    'ats': 'Fischer Connectors careers',
    'expected_url': 'https://fischerconnectors.com/en/about-us/join-us/job-openings/',
    'expected_urls': ['https://fischerconnectors.com/en/about-us/join-us/job-openings'],
    'url': 'https://fischerconnectors.com/en/about-us/join-us/job-openings/',
    'evidence': 'Official Fischer Connectors openings page publishes the employer\'s first-party job-detail links and full public descriptions.',
}})

# General Dynamics Information Technology COMP-0011: the official GDIT
# careers page links the employer-scoped Workday External_Career_Site board.
# Keep the public board URL pinned so generic Workday routing preserves the
# GDIT tenant/site boundary rather than guessing from the parent company.
REPAIRS.update({'COMP-0011': {
    'company': 'General Dynamics Information Technology',
    'ats': 'Workday',
    'expected_url': 'https://www.gdit.com/careers/',
    'expected_urls': ['https://www.gdit.com/careers'],
    'url': 'https://gdit.wd5.myworkdayjobs.com/External_Career_Site',
    'evidence': 'Official GDIT careers source links the employer-scoped Workday External_Career_Site board; live installed validation was blocked before listing discovery.',
}})

# Glenair COMP-0489: the official North America page is an employment-interest
# form, explicitly not a job application.  Pin it to the guarded adapter so a
# generic browser scrape cannot infer an empty complete inventory.
REPAIRS.update({'COMP-0489': {
    'company': 'Glenair',
    'ats': 'Glenair employment inquiry',
    'expected_url': 'https://www.glenair.com/contact/employment.htm',
    'url': 'https://www.glenair.com/contact/employment.htm',
    'evidence': 'Official Glenair North America employment page states the form is not a job application and exposes no public ATS or job postings.',
}})

# Norseman Defense Technologies COMP-0303: the official homepage currently
# sends applicants to a LinkedIn company search. LinkedIn's guest shell is not
# an enumerable inventory, so keep the routing pinned to a guarded adapter.
REPAIRS.update({'COMP-0303': {
    'company': 'Norseman Defense Technologies',
    'ats': 'Norseman Defense careers',
    'expected_url': 'https://www.norseman.com/',
    'expected_urls': ['https://norseman.tech/', 'https://norseman.tech/company/careers'],
    'url': 'https://www.norseman.com/',
    'evidence': 'Official Norseman homepage links only to the LinkedIn company jobs search; LinkedIn guest output does not expose a complete employer-scoped inventory or full descriptions.',
}})

# Vertex Solutions COMP-0338: the official careers page links to an Indeed
# employer-management dashboard.  Pin the canonical source and guarded
# adapter; the dashboard is not a public employer-scoped inventory feed.
REPAIRS.update({'COMP-0338': {
    'company': 'Vertex Solutions',
    'ats': 'Indeed employer dashboard',
    'expected_url': 'https://www.vertexsolutions.com/careers/',
    'expected_urls': ['https://vertexsolutions.com/careers/', 'https://www.vertexsolutions.com/careers'],
    'url': 'https://www.vertexsolutions.com/careers/',
    'evidence': 'Official Vertex Solutions careers page links View Open Positions to an Indeed employer-management dashboard; no public employer-scoped listing feed was established.',
}})

# Aethercomm (COMP-0128) is now presented as "FG Aethercomm" inside
# Frontgrade's shared parent careers portal.  Keep the canonical parent page
# pinned, but do not let generic browser discovery treat the mixed board as an
# employer-scoped Aethercomm inventory.
REPAIRS.update({'COMP-0128': {
    'company': 'Aethercomm',
    'ats': 'Frontgrade shared careers',
    'expected_url': 'https://www.aethercomm.com/careers/',
    'expected_urls': [
        'https://www.aethercomm.com/careers',
        'https://careers.frontgrade.com/fg-locations',
    ],
    'url': 'https://careers.frontgrade.com/fg-locations',
    'evidence': (
        'Official Aethercomm careers route now resolves to Frontgrade\'s shared '
        'careers portal, which labels FG Aethercomm but does not expose a '
        'standalone employer-scoped public inventory; the adapter fails closed '
        'until an explicit Aethercomm scope is available.'
    ),
}})

# DroneDeploy's official careers page now redirects applicants to Procore after
# the acquisition.  Preserve the historical, employer-scoped DroneDeploy
# Lever board as the installed inventory source rather than importing Procore's
# mixed parent-company jobs.
REPAIRS.update({'COMP-0186': {
    'company': 'DroneDeploy',
    'ats': 'Lever',
    'expected_url': 'https://dronedeploy.com/about/careers',
    'expected_urls': [
        'https://dronedeploy.com/about/careers/',
        'https://www.dronedeploy.com/careers',
        'https://www.dronedeploy.com/careers/',
    ],
    'url': 'https://api.lever.co/v0/postings/dronedeploy',
    'evidence': (
        'Official DroneDeploy careers page states that roles are now listed at '
        'Procore; the public DroneDeploy Lever board is retained as the '
        'employer-scoped inventory and excludes Procore parent roles.'
    ),
}})

# ECS Solutions (COMP-0405): the official ECS site identifies Magnum Systems'
# careers page as the parent/official route, whose public careers link resolves
# to the employer-specific iSolved board. Pin the board so generic discovery
# cannot mistake the parent page or an empty HTML shell for an inventory.
REPAIRS.update({'COMP-0405': {
    'company': 'ECS Solutions',
    'ats': 'isolved',
    'expected_url': 'https://magnumsystems.com/about/careers/',
    'expected_urls': [
        'https://magnumsystems.com/about/careers',
        'https://www.magnumsystems.com/about/careers/',
        'https://www.magnumsystems.com/about/careers',
    ],
    'url': 'https://magnumsystems.isolvedhire.com/jobs/',
    'evidence': (
        'Official ECS Solutions careers route is the Magnum Systems careers '
        'page; it links the employer-specific Magnum Systems iSolved public '
        'jobs board. The installed iSolved adapter is used with this pinned '
        'scope and fails closed when the board is empty or inaccessible.'
    ),
}})

# Final Calytrix source repair.  This intentionally appears after all batch
# repairs so legacy queue entries cannot restore the dead /careers route.
REPAIRS.update({'COMP-0339': {
    'company': 'Calytrix Technologies',
    'ats': 'Browser',
    'expected_url': 'https://www.calytrix.com/',
    'expected_urls': [
        'https://calytrix.com/',
        'https://calytrix.com/careers/',
        'https://calytrix.com/careers',
        'https://www.calytrix.com/careers/',
        'https://www.calytrix.com/careers',
    ],
    'url': 'https://www.calytrix.com/',
    'evidence': (
        'Official Calytrix homepage is the only current first-party recruiting '
        'source. Its navigation exposes no careers/jobs link; /careers/ is a '
        'verified 404; robots.txt points to a WordPress sitemap whose only '
        'index is a users sitemap. No employer-scoped public ATS or complete '
        'first-party job inventory was established. Browser routing must fail '
        'closed and must not infer zero jobs from third-party snippets.'
    ),
}})

# RapidDeploy is now represented inside Motorola Solutions' official shared
# Workday tenant.  The query is a guarded company handoff; the dedicated
# adapter still validates every detail and fails closed on mixed scope.
REPAIRS.update({'COMP-0470': {
    'company': 'RapidDeploy',
    'ats': 'Workday (RapidDeploy scoped)',
    'expected_url': 'https://www.motorolasolutions.com/en_us/about/careers.html',
    'expected_urls': [
        'https://www.rapiddeploy.com/',
        'https://www.rapiddeploy.com/careers',
        'https://www.motorolasolutions.com/en_us/about/careers.html',
    ],
    'url': 'https://motorolasolutions.wd5.myworkdayjobs.com/Careers?q=RapidDeploy',
    'evidence': (
        'RapidDeploy redirects to Motorola Solutions, whose official Workday '
        'tenant exposes the RapidDeploy search handoff. The adapter requires '
        'RapidDeploy attribution on every full detail and rejects mixed scope.'
    ),
}})

# IERUS's historical JobScore feed host now redirects to the canonical
# careers.jobscore.com tenant.  Accept already-saved source aliases so queued
# rows remain eligible for this exact employer repair, while recording only
# the canonical feed for new reads.
REPAIRS.update({'COMP-0449': {
    'company': 'IERUS Technologies',
    'ats': 'JobScore',
    'expected_url': 'https://ierustech.com/careers/open-positions/',
    'expected_urls': [
        'https://careers.jobscore.com/jobs/ierustechnologiesinc/feed.atom',
        'https://hire.jobscore.com/jobs/ierustechnologiesinc/feed.atom',
        'https://www.jobscore.com/jobs/ierustechnologiesinc/feed.atom',
    ],
    'url': 'https://careers.jobscore.com/jobs/ierustechnologiesinc/feed.atom',
    'evidence': (
        'Official IERUS Technologies open-positions page leads to the exact '
        'IERUS JobScore tenant. The historical hire.jobscore.com Atom feed '
        'redirects to careers.jobscore.com, whose complete tenant feed '
        'contains full public descriptions; both legacy and self-feed aliases '
        'are retained only for source compatibility.'
    ),
}})

# Serve Robotics' official careers page embeds this employer-specific Ashby
# board.  Keep the original careers URL as the only automatic-repair trigger:
# altered spreadsheet sources must continue through their configured route.
REPAIRS.update({'COMP-0542': {
    'company': 'Serve Robotics',
    'ats': 'Ashby',
    'expected_url': 'https://www.serverobotics.com/careers/',
    'expected_urls': ['https://www.serverobotics.com/careers'],
    'url': 'https://jobs.ashbyhq.com/serverobotics',
    'evidence': (
        'Official Serve Robotics careers page embeds the employer-scoped '
        'serverobotics Ashby board; the public posting API publishes the '
        'complete inventory with descriptions.'
    ),
}})

# Ubiquiti's official careers site links the employer-specific Greenhouse
# tenant.  The source guard retains a later manual source change for review.
REPAIRS.update({'COMP-0749': {
    'company': 'Ubiquiti',
    'ats': 'Greenhouse',
    'expected_url': 'https://careers.ui.com/',
    'expected_urls': ['https://careers.ui.com'],
    'url': 'https://job-boards.greenhouse.io/ubiquiti',
    'evidence': (
        'Official Ubiquiti careers pages link the employer-scoped ubiquiti '
        'Greenhouse tenant, whose public board API provides complete job '
        'content and metadata.'
    ),
}})

# RightHand Robotics' official careers page embeds the whole public Breezy
# tenant.  Pin its board root: individual role links would not prove the
# employer's complete inventory.
REPAIRS.update({'COMP-0710': {
    'company': 'RightHand Robotics',
    'ats': 'Breezy HR',
    'expected_url': 'https://www.righthandrobotics.com/careers',
    'expected_urls': [
        'https://www.righthandrobotics.com/careers/',
        'https://righthandrobotics.com/careers',
        'https://righthandrobotics.com/careers/',
    ],
    'url': 'https://righthand-robotics.breezy.hr/',
    'evidence': (
        'RightHand Robotics official careers page embeds the unfiltered '
        'righthand-robotics.breezy.hr widget. The public Breezy inventory and '
        'each public detail page are employer-scoped and publish full descriptions.'
    ),
}})

# Aerotech's official careers page embeds this employer-specific JazzHR board.
# Retain the official page as the only automatic-repair trigger so a later
# spreadsheet source change remains visible for review instead of being hidden.
REPAIRS.update({'COMP-0789': {
    'company': 'Aerotech',
    'ats': 'JazzHR',
    'expected_url': 'https://www.aerotech.com/careers/search-all/',
    'expected_urls': ['https://www.aerotech.com/careers/search-all'],
    'url': 'https://aerotech.applytojob.com/apply/',
    'evidence': (
        'Aerotech\'s official careers page embeds the employer-specific '
        'aerotech.applytojob.com JazzHR board. Its public jobs-list container '
        'links only Aerotech job details, each with a complete public description.'
    ),
}})

# Zebra's official careers page provides one unfiltered employer Workday board
# plus several job-family highlights. Pin only the unfiltered board so the
# routing layer cannot mistake a highlighted subset for the full inventory.
REPAIRS.update({'COMP-0538': {
    'company': 'Zebra Technologies',
    'ats': 'Workday',
    'expected_url': 'https://www.zebra.com/us/en/about-zebra/careers.html',
    'url': 'https://zebra.wd501.myworkdayjobs.com/Zebra_careers',
    'evidence': (
        'Zebra\'s official careers page labels its unfiltered Zebra_careers '
        'Workday link as the primary jobs action. The same page separately '
        'links job-family highlights, which are intentionally excluded from '
        'this full-inventory route.'
    ),
}})

# CrowdStrike's official careers page distinguishes its unfiltered Workday
# "View job postings" board from a talent-community page and job-family
# highlights. Only the complete employer board is safe to route automatically.
REPAIRS.update({'COMP-0663': {
    'company': 'CrowdStrike',
    'ats': 'Workday',
    'expected_url': 'https://www.crowdstrike.com/careers/',
    'expected_urls': ['https://www.crowdstrike.com/en-us/careers/'],
    'url': 'https://crowdstrike.wd5.myworkdayjobs.com/crowdstrikecareers',
    'evidence': (
        'CrowdStrike\'s official careers page labels the unfiltered '
        'crowdstrikecareers Workday link "View job postings". Talent-community '
        'and Job_Family links are separate, narrower actions and are excluded.'
    ),
}})

# Bentley's official careers page labels its unfiltered Workday board "Browse
# all jobs" and separately provides example keyword searches. Preserve the
# full board route so example searches never become a false inventory scope.
REPAIRS.update({'COMP-0667': {
    'company': 'Bentley Systems',
    'ats': 'Workday',
    'expected_url': 'https://www.bentley.com/careers/',
    'expected_urls': ['https://www.bentley.com/en/company/careers/'],
    'url': 'https://bentleysystems.wd5.myworkdayjobs.com/bentley',
    'evidence': (
        'Bentley\'s official careers page labels the unfiltered Workday '
        'bentley board "Browse all jobs". Its ProjectWise, AI, and software '
        'developer links are keyword examples and are excluded from routing.'
    ),
}})

# Booz Allen's official careers hostname redirects to the public careers page,
# which links this unfiltered employer Workday site.  Restrict repair to the
# recorded official source so later spreadsheet edits remain visible for review.
REPAIRS.update({'COMP-0623': {
    'company': 'Booz Allen Hamilton',
    'ats': 'Workday',
    'expected_url': 'https://careers.boozallen.com',
    'expected_urls': ['https://careers.boozallen.com/'],
    'url': 'https://bah.wd1.myworkdayjobs.com/BAH_Jobs',
    'evidence': (
        'The official careers.boozallen.com route redirects to '
        'www.boozallen.com/careers.html, which links the unfiltered '
        'bah.wd1.myworkdayjobs.com/BAH_Jobs public Workday board.'
    ),
}})

# Fortinet's official careers page links this unfiltered Oracle Candidate
# Experience site. Limit the repair to the recorded official page so manual
# source changes remain reviewable.
REPAIRS.update({'COMP-0660': {
    'company': 'Fortinet',
    'ats': 'Oracle Fusion',
    'expected_url': 'https://www.fortinet.com/corporate/careers',
    'expected_urls': ['https://www.fortinet.com/corporate/careers/'],
    'url': 'https://edel.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_2001',
    'evidence': (
        'Fortinet\'s official careers page links the unfiltered '
        'edel.fa.us2.oraclecloud.com Oracle Candidate Experience site CX_2001.'
    ),
}})

# Power Integrations embeds this Jobvite board from its official careers page.
# The embed's nl/fr display flags normalize to the unfiltered board route.
REPAIRS.update({'COMP-0791': {
    'company': 'Power Integrations',
    'ats': 'Jobvite',
    'expected_url': 'https://www.power.com/company/careers',
    'expected_urls': ['https://www.power.com/company/careers/'],
    'url': 'https://jobs.jobvite.com/power-integrations/jobs',
    'evidence': (
        'Power Integrations\' official careers page embeds '
        'jobs.jobvite.com/power-integrations/?nl=1&fr=true; those exact '
        'Jobvite presentation flags canonicalize to the unfiltered employer board.'
    ),
}})

# Danfoss publishes its full employer inventory on this first-party
# SuccessFactors Jobs2Web search route. The empty keyword query retains the
# whole board rather than any job-family or geographic subset.
REPAIRS.update({'COMP-0570': {
    'company': 'Danfoss',
    'ats': 'SuccessFactors',
    'expected_url': 'https://jobs.danfoss.com/',
    'expected_urls': ['https://jobs.danfoss.com'],
    'url': 'https://jobs.danfoss.com/search/?q=&sortColumn=referencedate&sortDirection=desc',
    'evidence': (
        'Danfoss\' official careers site is the jobs.danfoss.com '
        'SuccessFactors Jobs2Web tenant and labels /search/ as Search Jobs; '
        'the repaired route uses its empty unfiltered search.'
    ),
}})

REPAIRS.update({'COMP-0560': {
    'company': 'Festo',
    'ats': 'SuccessFactors',
    'expected_url': 'https://jobs.festo.com/viewalljobs/',
    'expected_urls': ['https://jobs.festo.com/viewalljobs', 'https://jobs.festo.com/search/'],
    'url': 'https://jobs.festo.com/search/?q=&sortColumn=referencedate&sortDirection=desc',
    'evidence': (
        "Festo's category directory links its official unfiltered jobs search. "
        "Reference-date sorting is explicit from the first page onward."
    ),
}})

REPAIRS.update({'COMP-0588': {
    'company': 'Crown Equipment',
    'ats': 'SuccessFactors',
    'expected_url': 'https://www.crown.com/en-us/careers.html',
    'expected_urls': ['https://us-careers.crown.com/'],
    'url': 'https://us-careers.crown.com/search/?createNewAlert=false&q=&locationsearch=',
    'evidence': 'Crown official careers redirects to its us-careers.crown.com SuccessFactors tenant and labels this empty-query Search Jobs route Apply Now.',
}})

# onsemi's official careers page labels the unfiltered CX_1001 Oracle site
# "Search & Apply" and separately links manufacturing, engineering, and
# internship subsets. Route only the complete company board.
REPAIRS.update({'COMP-0731': {
    'company': 'onsemi',
    'ats': 'Oracle Fusion',
    'expected_url': 'https://www.onsemi.com/careers/professionals/career-opportunities',
    'url': 'https://hctz.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001',
    'evidence': (
        'onsemi\'s official career-opportunities page links the unfiltered '
        'hctz Oracle Candidate Experience site CX_1001 as "Search & Apply". '
        'Manufacturing, engineering, and internship links are separate subsets.'
    ),
}})

# Texas Instruments' custom careers host explicitly publishes the canonical
# Oracle API host and candidate-site identifier in its public HTML base tag.
# This is a host-to-tenant mapping, not an inference from a static asset.
REPAIRS.update({'COMP-0727': {
    'company': 'Texas Instruments',
    'ats': 'Oracle Fusion',
    'expected_url': 'https://careers.ti.com/en/sites/CX/jobs',
    'expected_urls': ['https://careers.ti.com/en/sites/CX'],
    'url': 'https://edbz.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX',
    'evidence': (
        'Texas Instruments\' public careers HTML publishes data-apibaseurl '
        'and data-fahosturl as edbz.fa.us2.oraclecloud.com and data-sitenumber '
        'as CX, establishing the canonical Oracle Candidate Experience mapping.'
    ),
}})

# Garrett Motion's official careers page labels this unfiltered em2 Oracle
# Candidate Experience board "Job Opportunities". Its other links are
# keyword subsets, which must not replace the full employer inventory.
REPAIRS.update({'COMP-0638': {
    'company': 'Garrett Motion',
    'ats': 'Oracle Fusion',
    'expected_url': 'https://www.garrettmotion.com/careers/',
    'expected_urls': ['https://www.garrettmotion.com/careers'],
    'url': 'https://ehth.fa.em2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_2001',
    'evidence': (
        'Garrett Motion\'s official careers page labels the unfiltered em2 '
        'Oracle Candidate Experience site CX_2001 "Job Opportunities" and '
        'separately provides keyword-filtered role links.'
    ),
}})

REPAIRS.update({'COMP-0573': {
    'company': 'ATS Corporation', 'ats': 'SuccessFactors',
    'expected_url': 'https://jobs.atsautomation.com/',
    'url': 'https://jobs.atsautomation.com/search/?createNewAlert=false&q=&locationsearch=&optionsFacetsDD_brand=&optionsFacetsDD_country=&optionsFacetsDD_location=&optionsFacetsDD_lang=',
    'evidence': 'ATS official jobs site publishes the unfiltered SuccessFactors search form; featured industrial-automation searches are excluded.',
}})


# Employer-scoped public boards qualified 2026-12-02.
REPAIRS.update({'COMP-0654': {'company': 'Relativity Space',
               'ats': 'Greenhouse',
               'expected_url': 'https://www.relativityspace.com/careers',
               'url': 'https://job-boards.greenhouse.io/relativity',
               'evidence': 'Public employer-named Greenhouse board; '
                           'normal-dispatch read-only validation returned '
                           'complete.'},
 'COMP-0664': {'company': 'Cloudflare',
               'ats': 'Greenhouse',
               'expected_url': 'https://www.cloudflare.com/careers/',
               'url': 'https://job-boards.greenhouse.io/cloudflare',
               'evidence': 'Public employer-named Greenhouse board; '
                           'normal-dispatch read-only validation returned '
                           'complete.'},
 'COMP-0799': {'company': 'Tomorrow.io',
               'ats': 'Greenhouse',
               'expected_url': 'https://www.tomorrow.io/careers/',
               'url': 'https://job-boards.greenhouse.io/tomorrow',
               'evidence': 'Public employer-named Greenhouse board; '
                           'normal-dispatch read-only validation returned '
                           'complete.'},
 'COMP-0662': {'company': 'Zscaler',
               'ats': 'Greenhouse',
               'expected_url': 'https://www.zscaler.com/careers',
               'url': 'https://job-boards.greenhouse.io/zscaler',
               'evidence': 'Public employer-named Greenhouse board; '
                           'normal-dispatch read-only validation returned '
                           'complete.'},
 'COMP-0719': {'company': 'Lucid Motors',
               'ats': 'Greenhouse',
               'expected_url': 'https://lucidmotors.com/careers',
               'url': 'https://job-boards.greenhouse.io/lucidmotors',
               'evidence': 'Public employer-named Greenhouse board; '
                           'normal-dispatch read-only validation returned '
                           'complete.'}})

REPAIRS.update({'COMP-0318': {'company': 'Metrea',
               'ats': 'Greenhouse',
               'expected_url': 'https://www.metrea.aero/careers',
               'url': 'https://job-boards.greenhouse.io/84674th44metrea9999',
               'evidence': 'Employer-named public ATS board; normal dispatch '
                           'returned complete with positive postings.'},
 'COMP-0578': {'company': 'Dusty Robotics',
               'ats': 'Rippling',
               'expected_url': 'https://www.dustyrobotics.com/careers',
               'url': 'https://ats.rippling.com/dusty-robotics-inc/jobs',
               'evidence': 'Employer-named public ATS board; normal dispatch '
                           'returned complete with positive postings.'},
 'COMP-0110': {'company': 'goTenna',
               'ats': 'Rippling',
               'expected_url': 'https://gotenna.com/pages/jobs',
               'url': 'https://ats.rippling.com/gotenna-inc/jobs',
               'evidence': 'Employer-named public ATS board; normal dispatch '
                           'returned complete with positive postings.'}})

REPAIRS.update({'COMP-0537': {'company': 'Mobile Industrial Robots (MiR)', 'ats': 'SuccessFactors', 'expected_url': 'https://mobile-industrial-robots.com/about/career/open-vacancies', 'url': 'https://jobs.teradyne.com/MiR/search/', 'evidence': 'Official MiR careers portal links the dedicated MiR subsidiary job search; posting paths must remain /MiR/job/.'}})

REPAIRS.update({'COMP-0626': {'ats': 'iCIMS',
               'company': 'LMI',
               'evidence': 'Official LMI careers page names this iCIMS tenant; '
                           'normal dispatch returned 200 complete records.',
               'expected_url': 'https://careers.lmi.org/',
               'url': 'https://careers-lmi.icims.com/jobs/search?ss=1'}})

REPAIRS.update({'COMP-0605': {'ats': 'SmartRecruiters',
               'company': 'Syntegon',
               'evidence': 'Employer-named public SmartRecruiters board; '
                           'normal dispatch returned complete with 98 '
                           'postings.',
               'expected_url': 'https://jobs.syntegon.com/en/',
               'url': 'https://jobs.smartrecruiters.com/SYNTEGON'}})
