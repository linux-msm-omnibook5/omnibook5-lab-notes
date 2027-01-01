"""Index of the lab notes: one line per note, by topic, newest first."""
import re,pathlib,collections,sys
root=pathlib.Path(sys.argv[1]); D=root/'docs'
T=[('Runbooks',r'^linux-runbook|^day0-runbook'),('Results, kernel by kernel',r'^runbook-results|^linux-next-results|^board-v2-results|^collect-39|^qcom-next-first-boot|^device-tree-first-boot|^lab-boot'),
('Kernel builds and plans',r'^kernel-|^qcom-next|^build-env|^reference-builds|^newest-mainline|^edp-phy-backport'),
('Device tree, pins and rails',r'^device-tree|^dt-audit|^daily-device|^reserved-pins|^regulators|^pep-|^linux-node|^hardware|^glymur-reference|^not-wired'),
('Display and GPU',r'^display|^edp|^external-display|^gpu|^gmu|^mahua-gpu|^mesa|^boot-logo'),
('Audio',r'^audio|^headset|^speaker'),('USB, charging and battery',r'^usb|^eusb2|^battmgr|^charge|^camera-usb'),
('Sleep, power, CPU and heat',r'^suspend|^wake|^power|^device-power|^cpuidle|^thermal|^fan-|^boot-log'),
('EC, keyboard, camera, sensors',r'^ec-|^keyboard|^camera|^sensors'),('Video and NPU',r'^video|^npu'),
('Clock, TPM, UEFI and keys',r'^rtc|^tpm|^uefi'),('Upstream',r'^upstream|^community|^qualcomm|^repository-audit|^audit|^fedora'),
('Windows',r'^windows|^hp-software|^manual-hp'),('First weeks: ACPI boot and evidence',r'')]
def title(p):
    for l in p.read_text(encoding='utf8').splitlines():
        if l.startswith('# '): return re.sub(r',? ?(?:\()?(September|October|November|December) \d+,? 2026\)?','',l[2:]).strip().rstrip(':,').replace('|','/')
    return p.stem
g=collections.OrderedDict((t,[]) for t,_ in T)
for p in D.glob('*.md'):
    if p.name in('progress-log.md',): continue
    for t,r in T:
        if re.search(r,p.name): break
    m=re.search(r'(\d{4}-\d\d-\d\d)',p.name); g[t].append((m[1] if m else '',p.name,title(p)))
out=['# Index of the notes','','Newest first in each topic. Made by `make-index.py`; run it again after adding a note.','']
for t,L in g.items():
    if not L: continue
    out+=[f'## {t}','','| Date | Note |','| --- | --- |']
    out+=[f'| {d or "undated"} | [{ti}](docs/{n}) |' for d,n,ti in sorted(L,key=lambda x:(x[0],x[1]),reverse=True)]+['']
(root/'INDEX.md').write_text('\n'.join(out).rstrip()+'\n',encoding='utf8',newline='\n'); print({t:len(L) for t,L in g.items()})
