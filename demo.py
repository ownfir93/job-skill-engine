import argparse, json
from signals import fetch, normalize, rank

parser=argparse.ArgumentParser(description='Job board signal ranking; synthetic by default.')
parser.add_argument('--provider',choices=['greenhouse','lever','ashby'])
parser.add_argument('--slug')
parser.add_argument('--company')
args=parser.parse_args()
if any([args.provider,args.slug,args.company]):
    if not all([args.provider,args.slug,args.company]):
        parser.error('All three live source options are required')
    signals=fetch(args.provider,args.slug,args.company)
else:
    signals=list(normalize('greenhouse','fictional-acme','Fictional Acme',{'jobs':[
        {'id':1,'title':'Revenue Systems Engineer','location':{'name':'Remote'},
         'content':'<p>Own CRM and marketing automation integrations.</p>','absolute_url':'https://example.invalid/1'},
        {'id':2,'title':'Designer','content':'<p>Build a design system.</p>','absolute_url':'https://example.invalid/2'}
    ]}))
print(json.dumps(rank(signals,{'crm':5,'automation':4,'revenue systems':3}),indent=2))
