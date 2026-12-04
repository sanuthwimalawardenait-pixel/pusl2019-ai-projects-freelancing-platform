"""
m3_app_checks.py - 36 automatic checks of every Member 3 page and action.
Run on a FRESH database (it adds and changes data):
    python tests/m3_app_checks.py
Each line prints PASS or FAIL; the last line gives the total.
"""
import re, sys
import os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from app import app
import mysql.connector
app.testing = True
c = app.test_client()
res = []
def check(name, cond):
    res.append(cond); print("PASS" if cond else "FAIL", name)
def tok(html): return re.search(r'name="csrf" value="([0-9a-f]+)"', html).group(1)
import html as H
def flashes(html): return [(k, H.unescape(m)) for k, m in re.findall(r'class="alert alert-(\w+)">([^<]*)<', html)]
def sql(q):
    cn = mysql.connector.connect(host=os.getenv('DB_HOST','127.0.0.1'), user=os.getenv('DB_USER','root'), password=os.getenv('DB_PASSWORD',''), database=os.getenv('DB_NAME','ai_freelance_platform')); cu = cn.cursor(); cu.execute(q); r = cu.fetchall(); cn.close(); return r

# FT: browse
check("F1 home redirects to catalogue", c.get('/').status_code == 302)
h = c.get('/catalogue/').get_data(as_text=True)
check("F2 catalogue shows 19 active skills / 13 active services", "19 skills and 13 services found" in h)
check("F3 inactive Theano hidden", "Theano" not in h)
h = c.get('/catalogue/?q=forecast').get_data(as_text=True)
check("F4 keyword filter", "Time Series Forecasting" in h and "Sales Forecasting Report" in h and "Prompt Engineering" not in h)
h = c.get('/catalogue/?show=skills').get_data(as_text=True)
check("F5 show skills only", "19 skills and 0 services" in h)
# FT: my skills
h = c.get('/catalogue/my-skills?freelancer_id=8').get_data(as_text=True)
check("F6 my skills lists Hiruni's 2", "Hiruni Gunasekara's skills" in h and "(2)" in h)
t = tok(h)
form = {'csrf': t, 'action': 'add', 'add': ['1', '11', '12', '13'],
        'level_1': 'Intermediate', 'years_1': '1', 'level_11': 'Advanced', 'years_11': '2',
        'level_12': 'Intermediate', 'years_12': '1', 'level_13': 'Beginner', 'years_13': '1'}
h = c.post('/catalogue/my-skills', data=form, follow_redirects=True).get_data(as_text=True)
check("F7 add four skills at once", ('success', 'Added: Python for Machine Learning, Prompt Engineering, Retrieval-Augmented Generation, LLM Fine-tuning.') in flashes(h) and "(6)" in h)
h = c.post('/catalogue/my-skills', data={'csrf': t, 'action': 'add', 'add': ['18'], 'level_18': 'Expert', 'years_18': '4'}, follow_redirects=True).get_data(as_text=True)
check("F8 duplicate skill gives friendly error", any('already have "Speech Recognition"' in m for _, m in flashes(h)))
h = c.post('/catalogue/my-skills', data={'csrf': t, 'action': 'update', 'skill_id': '5', 'level': 'Intermediate', 'years': '2'}, follow_redirects=True).get_data(as_text=True)
check("F9 update skill level", ('success', 'Skill updated.') in flashes(h) and sql("select proficiency_level, years_experience from freelancer_skill where freelancer_id=8 and skill_id=5") == [('Intermediate', 2)])
h = c.post('/catalogue/my-skills', data={'csrf': t, 'action': 'update', 'skill_id': '5', 'level': 'Guru', 'years': '2'}, follow_redirects=True).get_data(as_text=True)
check("F10 invalid level rejected by app", any(k == 'error' for k, _ in flashes(h)))
h = c.post('/catalogue/my-skills', data={'csrf': t, 'action': 'add', 'add': ['2'], 'level_2': 'Expert', 'years_2': '-3'}, follow_redirects=True).get_data(as_text=True)
check("F11 negative years rejected", any('years of experience' in m for _, m in flashes(h)))
r = c.post('/catalogue/my-skills', data={'csrf': 'bad', 'action': 'remove', 'skill_id': '5'})
check("F12 bad CSRF token -> 400", r.status_code == 400)
h = c.post('/catalogue/my-skills', data={'csrf': t, 'action': 'remove', 'skill_id': '13'}, follow_redirects=True).get_data(as_text=True)
check("F13 remove skill", ('success', 'Skill removed.') in flashes(h))
c.post('/catalogue/my-skills', data={'csrf': t, 'action': 'add', 'add': ['13'], 'level_13': 'Beginner', 'years_13': '1'})
# suspended
h = c.get('/catalogue/my-skills?freelancer_id=9').get_data(as_text=True)
check("F14 suspended account warning", "This account is Suspended" in h)
h = c.post('/catalogue/my-skills', data={'csrf': t, 'action': 'add', 'add': ['2'], 'level_2': 'Expert', 'years_2': '1'}, follow_redirects=True).get_data(as_text=True)
check("F15 suspended cannot add", any('Suspended' in m and k == 'error' for k, m in flashes(h)))
# services
h = c.get('/catalogue/my-services?freelancer_id=4').get_data(as_text=True)
check("F16 my services Tharushi (3)", "Tharushi Silva's services" in h and "(3)" in h)
h = c.post('/catalogue/my-services', data={'csrf': t, 'action': 'add', 'add': ['6'], 'rate_6': '95000', 'days_6': '10'}, follow_redirects=True).get_data(as_text=True)
check("F17 add service", any('Added: Sentiment Analysis Pipeline' in m for _, m in flashes(h)))
h = c.post('/catalogue/my-services', data={'csrf': t, 'action': 'add', 'add': ['1'], 'rate_1': '1', 'days_1': '1'}, follow_redirects=True).get_data(as_text=True)
check("F18 duplicate service friendly error", any('already offer' in m for _, m in flashes(h)))
h = c.post('/catalogue/my-services', data={'csrf': t, 'action': 'update', 'service_id': '6', 'rate': '99000.50', 'days': '400'}, follow_redirects=True).get_data(as_text=True)
check("F19 days 400 rejected", any(k == 'error' for k, _ in flashes(h)))
h = c.post('/catalogue/my-services', data={'csrf': t, 'action': 'update', 'service_id': '6', 'rate': '99000.50', 'days': '12'}, follow_redirects=True).get_data(as_text=True)
check("F20 update service", ('success', 'Service updated.') in flashes(h))
h = c.post('/catalogue/my-services', data={'csrf': t, 'action': 'remove', 'service_id': '6'}, follow_redirects=True).get_data(as_text=True)
check("F21 remove service", ('success', 'Service removed.') in flashes(h))
# search
h = c.get('/catalogue/search?skills=1&skills=12&match=all&level=Intermediate').get_data(as_text=True)
names = re.findall(r'<h3>([^<]+)</h3>', h)
print("   ALL search ->", names)
check("F22 ALL-skills search includes Hiruni", "Hiruni Gunasekara" in names)
h2 = c.get('/catalogue/search?skills=1&skills=12&match=any').get_data(as_text=True)
check("F23 ANY returns >= ALL", len(re.findall(r'<h3>', h2)) >= len(names))
h = c.get('/catalogue/search?service=1').get_data(as_text=True)
check("F24 search by service", "Tharushi Silva" in h)
check("F25 suspended never in search", "Amaya" not in c.get('/catalogue/search?category=1').get_data(as_text=True))
# admin
h = c.get('/catalogue/admin?tab=skill').get_data(as_text=True)
check("F26 admin shows inactive Theano", "Theano" in h)
h = c.post('/catalogue/admin?tab=skill', data={'csrf': t, 'type': 'skill', 'action': 'save', 'name': 'Reinforcement Learning', 'category_id': '1', 'description': 'RL agents'}, follow_redirects=True).get_data(as_text=True)
check("F27 admin add skill", any('added' in m for _, m in flashes(h)))
new_id = sql("select skill_id from ai_skill where skill_name='Reinforcement Learning'")[0][0]
h = c.post('/catalogue/admin', data={'csrf': t, 'type': 'skill', 'action': 'save', 'id': str(new_id), 'name': 'Reinforcement Learning', 'category_id': '1', 'description': 'RL agents and policies'}, follow_redirects=True).get_data(as_text=True)
check("F28 admin edit skill", any('saved' in m for _, m in flashes(h)))
h = c.post('/catalogue/admin', data={'csrf': t, 'type': 'skill', 'action': 'save', 'name': 'Prompt Engineering', 'category_id': '1'}, follow_redirects=True).get_data(as_text=True)
check("F29 admin duplicate name -> friendly", any('already exists' in m for _, m in flashes(h)))
h = c.post('/catalogue/admin', data={'csrf': t, 'type': 'skill', 'action': 'delete', 'id': '1'}, follow_redirects=True).get_data(as_text=True)
check("F30 delete in-use skill blocked (1451)", any('still in use' in m for _, m in flashes(h)))
h = c.post('/catalogue/admin', data={'csrf': t, 'type': 'skill', 'action': 'deactivate', 'id': str(new_id)}, follow_redirects=True).get_data(as_text=True)
check("F31 deactivate", any('deactivated' in m for _, m in flashes(h)))
check("F32 deactivated hidden from dropdown", 'Reinforcement Learning' not in c.get('/catalogue/requirement-dropdowns').get_data(as_text=True))
h = c.post('/catalogue/admin', data={'csrf': t, 'type': 'skill', 'action': 'delete', 'id': str(new_id)}, follow_redirects=True).get_data(as_text=True)
check("F33 delete unused skill", any('deleted' in m for _, m in flashes(h)))
h = c.post('/catalogue/admin', data={'csrf': t, 'type': 'service', 'action': 'save', 'name': 'X', 'category_id': '1', 'standard_rate': '-5'}, follow_redirects=True).get_data(as_text=True)
check("F34 negative guide price rejected", any('Guide price' in m for _, m in flashes(h)))
h = c.get('/catalogue/admin?tab=category').get_data(as_text=True)
check("F35 categories tab", "skills," in h)
h = c.get('/catalogue/requirement-dropdowns').get_data(as_text=True)
check("F36 dropdown grouped + active only", '<optgroup' in h and 'Theano' not in h and 'Game AI Agent' not in h)
print(f"\n{sum(res)} of {len(res)} passed")
