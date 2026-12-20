import sys,json,zipfile,xml.etree.ElementTree as ET
from pathlib import PurePosixPath as Path
def check(filename):
 with zipfile.ZipFile(filename) as z:
  names=z.namelist()
  if z.testzip() or len(names)!=len(set(n.casefold() for n in names)): raise ValueError('Corrupt ZIP or duplicate paths')
  pairs={}
  for n in names:
   if not n.startswith('Assets/') or not n.lower().endswith('.json'):continue
   obj=json.loads(z.read(n).decode('utf-8-sig'))
   if 'instance' not in obj:continue
   path=n[:-5]+'.mra'
   root=ET.fromstring(z.read(path))
   rom=root.find('rom[@index="0"]')
   if root.tag!='misterromdescription' or rom is None or not rom.findall('.//part') or not rom.get('zip'): raise ValueError(path)
   outputs=[s.get('filename','') for s in obj['instance']['data_slots'] if s.get('filename','').lower().endswith('.rom')]
   if outputs and root.findtext('setname','')+'.rom' not in outputs:raise ValueError(n+' output mismatch')
   pairs[path]=outputs
  if not pairs:raise ValueError('No instances')
  for n in names:
   if n.startswith('Assets/') and n.lower().endswith('.mra') and n not in pairs: raise ValueError('Orphan '+n)
   if Path(n).suffix.lower() in ('.rom','.chd','.iso','.mp4','.mov','.avi'): raise ValueError(n)
  print(filename,len(pairs),'matched instances')
if __name__=='__main__':
 if len(sys.argv)<2:sys.exit('Usage: python check_mra.py Pocket.zip [...]')
 for name in sys.argv[1:]:check(name)
