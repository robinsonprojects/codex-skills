#!/usr/bin/env python3
"""Stream DTCC SEC equities daily files. Standard library only; no position inference."""
import argparse,collections,csv,datetime as dt,hashlib,io,json,pathlib,re,shutil,urllib.request,uuid,zipfile
from zoneinfo import ZoneInfo
DEFAULT=pathlib.Path.cwd()
TARGETS={'GME':('US36467W1099','36467W109'),'GME.WS':('US36467W1172','36467W117')}
WARRANT=re.compile(r'\bGME[. /_-]*(?:WS|WT|WTS|WARRANTS?)\b|\bGAMESTOP\b.{0,80}\bWARRANTS?\b')
COMMON=re.compile(r'\b(?:GME(?:\.N)?|GAMESTOP)\b')

def classify(r):
 ids=' '.join(r.get(k,'') or '' for k in ('Underlier ID-Leg 1','Underlier ID-Leg 2')).upper()
 text=' '.join(v or '' for k,v in r.items() if k and ('underlier' in k.lower() or 'underlying' in k.lower())).upper()
 exact=[t for t,terms in TARGETS.items() if any(re.search(r'(?<![A-Z0-9])'+term+r'(?![A-Z0-9])',ids) for term in terms)]
 if exact:return [{'instrument':t,'classification':'CONFIRMED','basis':'Exact ISIN/CUSIP in underlier ID field'} for t in exact]
 if WARRANT.search(text):return [{'instrument':'GME.WS','classification':'POSSIBLE','basis':'Warrant ticker/name; exact ID absent'}]
 if COMMON.search(text):return [{'instrument':'GME','classification':'POSSIBLE','basis':'GME name/RIC; exact ID absent; verify security mapping'}]
 return []

def converted(s, zone):
 if not s:return ''
 try:
  d=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
  if d.tzinfo is None:return 'UNRESOLVED_TIMEZONE'
  return d.astimezone(zone).strftime('%Y-%m-%d %H:%M:%S %Z')
 except ValueError:return 'UNPARSEABLE'

def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def run(date,base,archive=None,zone=dt.timezone.utc):
 name='SEC_CUMULATIVE_EQUITIES_'+date.strftime('%Y_%m_%d')+'.zip'
 url='https://kgc0418-tdw-data-0.s3.amazonaws.com/sec/eod/'+name
 token=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]
 raw=base/'To be discarded'/date.isoformat()/token;raw.mkdir(parents=True)
 dest=raw/name;out=base/'Findings'/date.isoformat()/token;out.mkdir(parents=True)
 meta={'timezone':str(zone),'status':'STARTED','file_date':date.isoformat(),'source_url':url,'accessed_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'archive_path':str(dest),'output_path':str(out)}
 print('Raw archive will be saved to: '+str(dest),flush=True)
 try:
  if archive:
   shutil.copy2(archive,dest);meta['acquisition']='Copied supplied archive';meta['supplied_archive']=str(archive)
  else:
   meta['acquisition']='Downloaded official archive'
   req=urllib.request.Request(url,headers={'User-Agent':'GME-DTCC-public-research/1.0'})
   with urllib.request.urlopen(req,timeout=120) as response,dest.open('xb') as f:shutil.copyfileobj(response,f)
  meta.update(bytes=dest.stat().st_size,sha256=digest(dest))
  rows=0;hits=[];seen=set();dupes=0;headers={}
  with zipfile.ZipFile(dest) as z:
   members=[n for n in z.namelist() if n.lower().endswith('.csv')]
   if members != [name[:-4]+'.csv']:raise ValueError('Unexpected source member/date; inspect archive before proceeding')
   for member in members:
    with z.open(member) as stream:
     reader=csv.DictReader(io.TextIOWrapper(stream,encoding='utf-8-sig'));headers[member]=reader.fieldnames
     required={'Dissemination Identifier','Original Dissemination Identifier','Action type','Underlier ID-Leg 1','Execution Timestamp','Event timestamp','Expiration Date','Notional amount-Leg 1','Notional currency-Leg 1'}
     if not required.issubset(reader.fieldnames or []):raise ValueError('Missing required columns; inspect changed schema')
     for line,r in enumerate(reader,2):
      rows+=1
      if None in r or any(v is None for v in r.values()):raise ValueError('Malformed CSV at row '+str(line))
      matches=classify(r)
      if not matches:continue
      sig=json.dumps(r,sort_keys=True)
      if sig in seen:dupes+=1;continue
      seen.add(sig)
      hits.append({'source_member':member,'source_row':line,'matches':matches,'record':r})
  if not rows:raise ValueError('Empty file; coverage not established')
  (out/'matched-records.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in hits))
  native=['Dissemination Identifier','Original Dissemination Identifier','Action type','Event type','Execution Timestamp','Event timestamp','Effective Date','Expiration Date','Notional amount-Leg 1','Notional currency-Leg 1','Notional amount-Leg 2','Notional currency-Leg 2','Total notional quantity-Leg 1','Quantity unit of measure-Leg 1','Underlier ID-Leg 1','Underlier ID-Leg 2','Unique Product Identifier','UPI FISN','UPI Underlier Name','Custom basket indicator']
  columns=['instrument','classification','basis','source_member','source_row','execution_converted','event_converted']+native
  counts=collections.Counter();conflicting=[];id_signatures={}
  for x in hits:
   rid=x['record']['Dissemination Identifier'];sig=json.dumps(x['record'],sort_keys=True)
   if rid in id_signatures and id_signatures[rid]!=sig:conflicting.append(rid)
   id_signatures[rid]=sig
  for target,filename in [('GME','gme-events.csv'),('GME.WS','warrant-events.csv')]:
   with (out/filename).open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=columns);w.writeheader()
    for x in hits:
     r=x['record']
     for m in x['matches']:
      if m['instrument']!=target:continue
      counts[(target,m['classification'],r['Action type'])]+=1
      w.writerow({**m,'source_member':x['source_member'],'source_row':x['source_row'],'execution_converted':converted(r.get('Execution Timestamp',''),zone),'event_converted':converted(r.get('Event timestamp',''),zone),**{k:r.get(k,'') for k in native}})
  meta.update(status='COMPLETE',rows_scanned=rows,matched_source_rows=len(hits),exact_duplicate_matches_removed=dupes,conflicting_event_ids=sorted(set(conflicting)),headers=headers,counts=[{'instrument':t,'classification':c,'action':a,'count':n} for (t,c,a),n in sorted(counts.items())],limits='Daily disclosed-underlier events only; no full lifecycle, chain-only search, net exposure or outstanding-position reconstruction. Reruns and revisions are separate source snapshots; never sum them.')
  lines=['# DTCC GME daily scan — '+date.isoformat(),'','| Instrument | Classification | Action | Events |','|---|---|---|---:|']
  lines += ['| '+' | '.join(map(str,[t,c,a,n]))+' |' for (t,c,a),n in sorted(counts.items())]
  lines += ['',f'Scanned {rows:,} rows. Matched {len(hits)} distinct source rows. No matches is a valid completed scan, not proof of no exposure.', '',meta['limits'],'','Execution and event timestamps are distinct; source timestamps and conversions in '+str(zone)+' are retained. File date is not execution date. No inferred parties, direction, actual hedges or price impact. Notional is not market value or cash invested. A derivative expiration is not necessarily underlying warrant expiration; 9999 dates are placeholders requiring review.','',f'Raw archive retained: {dest}',f'SHA256: {meta["sha256"]}',f'Source: {url}']
  (out/'findings.md').write_text('\n'.join(lines)+'\n')
 except Exception as e:
  meta.update(status='FAILED',error=str(e));raise
 finally:
  (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
  print(json.dumps({k:v for k,v in meta.items() if k!='headers'},indent=2),flush=True)
 return meta

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--date',help='YYYY-MM-DD, default yesterday in the selected zone')
 p.add_argument('--timezone',default='UTC',help='IANA time zone for date selection and converted timestamps')
 p.add_argument('--base',type=pathlib.Path,default=DEFAULT)
 p.add_argument('--archive',type=pathlib.Path,help='Copy an existing ZIP instead of downloading')
 a=p.parse_args()
 try:
  zone=dt.timezone.utc if a.timezone=='UTC' else ZoneInfo(a.timezone)
  date=dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(zone).date()-dt.timedelta(days=1)
 except (KeyError,ValueError) as error:
  p.error(str(error))
 run(date,a.base,a.archive,zone)
if __name__=='__main__':main()
