"""Substance blocks for Maintenance and Telehealth (Sandy 9 Dec 17:53Z: 'lack substance').
Facts read verbatim 9 Dec: City of Vancouver 'When you need a permit'; City of Surrey tenant improvement permit page;
CPSBC Practice Standard Virtual Care (v9.3); Acentech 'Acoustical privacy for exam rooms' (FGI 2022 outpatient).
Idempotent: block between <!--sb-start--> and <!--sb-end-->, inserted before the contact form."""
import re, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7"/></svg>'
NO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6v8M12 18v.5"/></svg>'
CSS = ('<style id="zs-sb">'
 '.sb{padding:clamp(64px,8vw,115px) 0}.sb.mist{background:#f3f6fa}'
 '.sb .wrap{width:min(var(--container),calc(100% - 2 * var(--gutter)));margin-inline:auto}'
 '.sb-k{margin:0 0 10px;font:600 .75rem/1.2 var(--display);letter-spacing:.1em;text-transform:uppercase;color:#1A73BB}'
 '.sb h2{margin:0;font:700 clamp(2rem,4vw,3.25rem)/1.02 var(--display);letter-spacing:-.035em;color:#0b1a33;max-width:18ch}'
 '.sb-lead{margin:14px 0 0;color:#4a5a70;font-size:1.05rem;line-height:1.55;max-width:58ch}'
 '.sb-two{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:36px}'
 '.sb-card{background:#fff;border:1px solid #e3e9f1;border-radius:20px;padding:26px 28px}'
 '.sb-card h3{margin:0 0 14px;font:700 1.2rem/1.2 var(--display);color:#0b1a33;display:flex;align-items:center;gap:10px}'
 '.sb-card h3 i{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:#e8f1fa}'
 '.sb-card.need h3 i{background:#0b1a33}.sb-card.need h3 i svg{stroke:#fff}'
 '.sb-card h3 svg{width:16px;height:16px;fill:none;stroke:#1A73BB;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}'
 '.sb-card ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}'
 '.sb-card li{padding-left:16px;position:relative;font-size:.98rem;line-height:1.45;color:#0b1a33}'
 '.sb-card li::before{content:"";position:absolute;left:0;top:.6em;width:6px;height:6px;border-radius:50%;background:#1A73BB}'
 '.sb-card li small{display:block;color:#5d6b80;font-size:.82rem;margin-top:2px}'
 '.sb-note{margin:20px 0 0;padding:16px 20px;border-left:3px solid #1A73BB;background:#fff;border-radius:0 12px 12px 0;font-size:.98rem;line-height:1.5;color:#0b1a33;max-width:80ch}'
 '.sb-grid{list-style:none;margin:36px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}'
 '.sb-grid li{background:#fff;border:1px solid #e3e9f1;border-radius:18px;padding:24px 24px 22px;display:flex;flex-direction:column;gap:8px}'
 '.sb-grid b{font:700 .8rem/1 var(--display);color:#1A73BB;letter-spacing:.06em}'
 '.sb-grid h3{margin:0;font:700 1.12rem/1.25 var(--display);color:#0b1a33}'
 '.sb-grid p{margin:0;font-size:.95rem;line-height:1.5;color:#4a5a70}'
 '.sb-grid p em{font-style:normal;color:#0b1a33;font-weight:600}'
 '.sb-src{margin:22px 0 0;font-size:.82rem;line-height:1.6;color:#5d6b80}.sb-src a{color:#1A73BB;text-decoration:underline}'
 '@media(max-width:900px){.sb-grid{grid-template-columns:1fr 1fr}}'
 '@media(max-width:640px){.sb-two,.sb-grid{grid-template-columns:1fr}.sb-card{padding:22px}}'
 '</style>')

def li(items):
    return ''.join('<li>%s</li>' % x for x in items)

MAINT = (
 '<section class="sb" aria-labelledby="sb-pm-h"><div class="wrap">'
 '<p class="sb-k">Permits</p><h2 id="sb-pm-h">Which jobs need a permit.</h2>'
 '<p class="sb-lead">Most repairs don’t. Moving a wall or a sink does. This is how Vancouver and Surrey draw the line, and we check with your city before we start.</p>'
 '<div class="sb-two"><div class="sb-card"><h3><i>' + CK + '</i>Usually no permit</h3><ul>' + li([
   'Interior painting', 'Replacing flooring', 'Replacing fixtures or cabinets',
   'Minor repairs that don’t change materials',
   'Replacing a faulty switch, outlet or fuse']) + '</ul></div>'
 '<div class="sb-card need"><h3><i>' + NO + '</i>Needs a permit</h3><ul>' + li([
   'Moving or adding walls or doors',
   'Moving plumbing, electrical or gas lines',
   'New or relocated sinks, fixtures or drains',
   'Renovating the space or changing its use',
   'New shelving, racking or built-in equipment<small>Listed by the City of Surrey</small>']) + '</ul></div></div>'
 '<p class="sb-note">In Surrey, electrical work in patient care areas, such as medical and dental clinics, needs drawings from an electrical engineer. We bring the engineer in when the job calls for one.</p>'
 '<p class="sb-src">Sources: <a href="https://vancouver.ca/home-property-development/when-you-need-a-permit.aspx" rel="noopener">City of Vancouver, When you need a permit</a> · '
 '<a href="https://www.surrey.ca/renovating-building-development/building/commercial-building-permits/tenant-and-landlord-improvement-building-permit" rel="noopener">City of Surrey, Tenant improvement building permit</a></p>'
 '</div></section>'
 '<section class="sb mist" aria-labelledby="sb-rd-h"><div class="wrap">'
 '<p class="sb-k">Before we come</p><h2 id="sb-rd-h">Send us four things.</h2>'
 '<p class="sb-lead">With these, the first visit fixes the problem instead of just looking at it.</p>'
 '<ul class="sb-grid four">'
 '<li><b>01</b><h3>Photos of the problem</h3><p>Close up and from the doorway. For equipment, the label with the model number.</p></li>'
 '<li><b>02</b><h3>Your hours</h3><p>When the room is free. We work early, late or between bookings so patients keep coming.</p></li>'
 '<li><b>03</b><h3>Your lease</h3><p>The repair clause. It says what you fix and what your landlord fixes, so the right person pays.</p></li>'
 '<li><b>04</b><h3>Your drawings</h3><p>Plans from your build, if you have them. They show what is behind the wall before anyone opens it.</p></li>'
 '</ul></div></section>')

TELE = (
 '<section class="sb mist" aria-labelledby="sb-th-h"><div class="wrap">'
 '<p class="sb-k">Built for video visits</p><h2 id="sb-th-h">What makes a room work on camera.</h2>'
 '<p class="sb-lead">A video visit needs what an exam room needs, plus quiet, light and a steady connection. Here is what we build in.</p>'
 '<ul class="sb-grid">'
 '<li><b>01</b><h3>Speech stays in the room</h3><p>Insulated walls run to the structure above. Healthcare acoustic guidance asks for <em>STC 50</em> between exam rooms without sound masking.</p></li>'
 '<li><b>02</b><h3>Doors that seal</h3><p>Gaskets on the frame and a drop seal at the bottom. Sliding doors leak sound, so consult rooms are better with hinged ones.</p></li>'
 '<li><b>03</b><h3>A quiet ceiling</h3><p>Acoustic ceiling tiles rated <em>CAC 40</em>, sealed light fixtures and lined air returns, so voices don’t travel over the wall.</p></li>'
 '<li><b>04</b><h3>Light on the face</h3><p>Soft light in front of the doctor and no bright window behind the screen, so the patient sees a face, not a silhouette.</p></li>'
 '<li><b>05</b><h3>A wired connection</h3><p>A network point at every consult desk, so a video visit doesn’t depend on the Wi-Fi in the hallway.</p></li>'
 '<li><b>06</b><h3>An exam room close by</h3><p>BC’s College says virtual care must include access to in-person care. When video isn’t enough, the patient walks down the hall.</p></li>'
 '</ul>'
 '<p class="sb-note">The College of Physicians and Surgeons of BC: if the virtual visit doesn’t allow an adequate assessment, the doctor must arrange a timely in-person one. A clinic that does both needs rooms for both.</p>'
 '<p class="sb-src">Sources: <a href="https://www.cpsbc.ca/files/pdf/CPSBC-PS-Virtual-Care.pdf" rel="noopener">CPSBC Practice Standard, Virtual Care</a> · '
 '<a href="https://www.acentech.com/resources/acoustical-privacy-for-exam-rooms/" rel="noopener">Acentech, Acoustical privacy for exam rooms (FGI Guidelines)</a></p>'
 '</div></section>')

for page, block in (('maintenance', MAINT), ('telehealth-equipment-integration', TELE)):
    f = os.path.join(R, page, 'index.html')
    s = open(f).read()
    s = re.sub(r'<!--sb-start-->.*?<!--sb-end-->', '', s, flags=re.S)
    s = s.replace('<section class="cf ', '<!--sb-start-->' + block + '<!--sb-end--><section class="cf ', 1)
    if 'zs-sb' not in s:
        s = s.replace('</head>', CSS + '<style>.sb-grid.four{grid-template-columns:repeat(4,minmax(0,1fr))}@media(max-width:900px){.sb-grid.four{grid-template-columns:1fr 1fr}}@media(max-width:640px){.sb-grid.four{grid-template-columns:1fr}}</style></head>', 1)
    open(f, 'w').write(s)
    print(page, s.count('sb-start'))
