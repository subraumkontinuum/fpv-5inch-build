# Usage: python site-tools/diagrams/system_overview.py  (run from the repo root)
R={'coral':('#FAECE7','#993C1D','#712B13'),'teal':('#E1F5EE','#0F6E56','#085041'),'purple':('#EEEDFE','#534AB7','#3C3489'),
   'amber':('#FAEEDA','#854F0B','#633806'),'gray':('#EFEFEF','#5E5E5E','#444444')}
o=[]
def box(x,y,w,t,s,c):
    f,st,tx=R[c]
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="56" rx="8" fill="{f}" stroke="{st}" stroke-width="1"/>')
    o.append(f'<text x="{x+w/2}" y="{y+19}" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="600" fill="{tx}">{t}</text>')
    o.append(f'<text x="{x+w/2}" y="{y+39}" text-anchor="middle" dominant-baseline="central" font-size="12" fill="{st}">{s}</text>')
def ln(x1,y1,x2,y2,d=False):
    da=' stroke-dasharray="5 4"' if d else ''
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#727272" stroke-width="1.5"{da} marker-end="url(#a)"/>')
def pa(d,dash=False):
    da=' stroke-dasharray="5 4"' if dash else ''
    o.append(f'<path d="{d}" fill="none" stroke="#727272" stroke-width="1.5"{da} marker-end="url(#a)"/>')
def cont(x,y,w,h,label,lx=None):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="#B3B3B3" stroke-width="1" stroke-dasharray="6 4"/>')
    o.append(f'<text x="{lx or x+15}" y="{y+18}" dominant-baseline="central" font-size="14" font-weight="600" fill="#2C2C2C">{label}</text>')
cont(20,40,650,360,'Velox 5in, in the air'); cont(20,430,650,230,'On the ground',245)
box(30,76,145,'6S battery','XT60, capacitor','amber'); box(193,76,145,'ESC + motors','DShot600, bidir','coral')
box(356,76,145,'Camera L2','analog video','teal'); box(519,76,145,'GPS + compass','UART5 + I2C','purple')
box(30,196,145,'RP3 receiver','ELRS, UART3','coral'); box(193,196,145,'Velox F7 SE','Gyro, baro, OSD','gray')
box(356,196,145,'VTX Pro32','5.8 GHz, 25 mW','teal'); box(519,196,145,'Bluetooth','UART6, phone setup','purple')
box(193,316,145,'Blackbox','128 MB, via USB','purple'); box(519,316,145,'Power out','5 V / 12 V (VTX)','amber')
ln(175,104,191,104); ln(265,196,265,134); ln(400,132,330,194); pa('M 591 132 L 591 168 L 310 168 L 310 194')
ln(338,224,354,224); ln(175,216,191,216); ln(193,238,177,238,True); ln(265,252,265,314); pa('M 320 252 L 320 290 L 591 290 L 591 314')
box(30,466,145,'Radio Pocket','EdgeTX, taming dial','coral'); box(356,466,145,'Skydroid','USB-C OTG, UVC','teal')
ln(80,466,80,254); ln(125,254,125,464,True); ln(428,252,428,464)
box(193,586,145,'PC','OBS, YOLO, tools','teal'); box(356,586,145,'Phone','UVC app','teal'); box(519,586,145,'Meta Quest 2','HDMI Link app','teal')
ln(428,522,428,584); pa('M 400 522 L 400 552 L 300 552 L 300 584'); pa('M 456 522 L 456 552 L 591 552 L 591 584'); ln(230,372,230,584,True)
lx=30
for c,t in [('coral','Control'),('teal','Video'),('purple','Sensors, data'),('amber','Power'),('gray','Flight controller')]:
    f,st,_=R[c]; o.append(f'<rect x="{lx}" y="683" width="14" height="14" rx="3" fill="{f}" stroke="{st}"/><text x="{lx+20}" y="690" dominant-baseline="central" font-size="12" fill="#444444">{t}</text>'); lx+=20+len(t)*6.2+16
o.append(f'<line x1="{lx}" y1="690" x2="{lx+30}" y2="690" stroke="#727272" stroke-width="1.5" stroke-dasharray="5 4"/><text x="{lx+38}" y="690" dominant-baseline="central" font-size="12" fill="#444444">Telemetry, logs</text>')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="1440" viewBox="0 0 680 720" font-family="Inter, Segoe UI, Helvetica, Arial, sans-serif">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1 1 L9 5 L1 9" fill="none" stroke="#727272" stroke-width="1.5"/></marker></defs>
<rect width="680" height="720" fill="#FFFFFF"/>
<text x="20" y="20" dominant-baseline="central" font-size="15" font-weight="600" fill="#2C2C2C">System overview: from battery and radio to the Meta Quest</text>
{chr(10).join(o)}
</svg>'''
open('docs/images/system-overview.svg','w').write(svg)
