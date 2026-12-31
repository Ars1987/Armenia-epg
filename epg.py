import requests, json, os, re, argparse
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo('Asia/Yerevan')
# AntiFriz timezone is not declared in HTML. Verify against live TV.
ANTI_TZ = ZoneInfo('Europe/Moscow')
DAYS = 7
TODAY = datetime.now(TZ).date()
CHANNELS = {'1tv.am':'Առաջին Ալիք HD','armenia.tv':'Արմենիա TV HD','am3abr':'Առաջինի Լրատվական Ալիք HD','atv.am':'ATV Армения HD','fastsports':'Fast Sports HD','fastsports1':'Fast Sports 1 HD','fastsports2':'Fast Sports 2 HD','kentron.am':'Կենտրոն HD','norhayastan.am':'Նոր Հայաստան HD'}
ANTI = {
'freenews.am':('FreeNews HD','free-news-am-hd-orig'),
'armnews24.am':('ArmNews24 HD','arm-news24-am-hd-orig'),
'shantserial.am':('Shant Serial HD','shant-serial-am-hd'),
'shantpremium.am':('Shant Premium HD','shant-premium-am-hd'),
'atvfilmzone.am':('ATV Filmzone HD','atv-filmzone-am-hd-orig'),
'armount.am':('Armount HD','armount-am-hd'),
'shantmusic.am':('Shant Music HD','shant-music-am-hd'),
'armmusic.am':('ArmMusic HD','arm-music-am-hd'),
'velari.am':('Velari HD','velari-am-hd'),
'21tv.am':('21TV HD','21tv-am-hd-orig'),
'shantkids.am':('Shant Kids HD','shant-kids-am-hd'),
}
CHANNELS.update({k:v[0] for k,v in ANTI.items()})
CHANNELS['artn.am'] = 'ARTN HD'
CHANNELS['usarmenia.am'] = 'USArmenia'
CHANNELS['armtoon.am'] = 'ArmToon TV'
CHANNELS['5tv.am'] = 'Հինգերորդ Ալիք HD'
CHANNELS['delta.am'] = 'Դելտա TV HD'
CHANNELS['boon.am'] = 'Բուն TV HD'
CHANNELS['tsayg.am'] = 'Ցայգ TV HD'
CHANNELS['syunik.am'] = 'Սյունիք TV'
CHANNELS['fortuna.am'] = 'Ֆորտունա TV HD'
CHANNELS['ararat.am'] = 'Արարատ TV'
CHANNELS['tavush.am'] = 'Տավուշ TV'
CHANNELS['lori.am'] = 'Լոռի TV'
CHANNELS['shoghakat.am'] = 'Շեմ'
CHANNELS['h2.am'] = 'Հ2 HD'
CHANNELS['shant.am'] = 'Շանթ TV HD'
CHANNELS['shantgyumri.am'] = 'Շանթ Գյումրի'
CHANNELS['yerkirmedia.am'] = 'Երկիր Մեդիա HD'
CHANNELS['noyantapan.am'] = 'Նոյյան Տապան'
CHANNELS['alphanews.am'] = 'AlphaNews HD'
CHANNELS['geghama.am'] = 'Գեղամա TV'
CHANNELS['abn.am'] = 'ABN HD'
CHANNELS['5tvplus.am'] = 'Հինգերորդ ալիք Plus HD'
CHANNELS['cineman.am'] = 'Կինոման HD'
CHANNELS['bazmots.am'] = 'Բազմոց HD'
CHANNELS['khaghaliq.am'] = 'ԽաղԱլիք HD'
CHANNELS['atvtava.am'] = 'Թավա TV HD'
CHANNELS['fitness.am'] = 'Ֆիթնես'
CHANNELS['lifehack.am'] = 'Լայֆհաք TV HD'
CHANNELS['haytv.am'] = 'Հայ TV'
CHANNELS['muzzon.am'] = 'Մուզզոն'
CHANNELS['armeniapremium.am'] = 'Armenia Premium HD'
CHANNELS['haykino.am'] = 'Հայ Կինո TV'
CHANNELS['jantv.am'] = 'Ջան TV'
CHANNELS['sineman.am'] = 'Սինեման TV'
CHANNELS['tuntunik.am'] = 'ՏունՏունիկ TV'
CHANNELS['comedy.am'] = 'Քոմեդի TV'
CHANNELS['1tvinternational.am'] = 'Առաջինի Միջազգային Ալիք HD'
CHANNELS['1tvamerica.am'] = 'Առաջին Ալիք Ամերիկա HD'
CHANNELS['cartoonito.hd'] = 'Cartoonito HD'
CHANNELS['fashionbox.hd'] = 'FashionBox HD'
CHANNELS['hgtv.hd'] = 'HGTV Home & Garden HD'
CHANNELS['luxury.hd'] = 'Luxury HD'
CHANNELS['cctv4.hd'] = 'CCTV-4 HD'
CHANNELS['nano.hd'] = 'NANO HD'
CHANNELS['songtvarmenia.hd'] = 'SongTV Armenia HD'
CHANNELS['songtvrussia.hd'] = 'SongTV Russia HD'
CHANNELS['cvetnyashki.tv'] = 'Цветняшки ТВ HD'
CHANNELS['englishclub.hd'] = 'English Club HD'
CHANNELS['planb.hd'] = 'Plan B HD'
FAST = ('fastsports','fastsports1','fastsports2')
session = requests.Session()
session.headers.update({'User-Agent':'Mozilla/5.0','Accept-Language':'hy,ru,en'})

def fix_encoding(text):
    if not isinstance(text,str): return text
    text=text.strip()
    for _ in range(2):
        if re.search(r'[\u0530-\u058F]',text): break
        for enc in ('latin-1','cp1252','cp1251'):
            try: candidate=text.encode(enc).decode('utf-8')
            except UnicodeError: continue
            if re.search(r'[\u0530-\u058F]',candidate) or (candidate!=text and any(c in candidate for c in 'ÔÕÖ')):
                text=candidate; break
        else: break
    return text

def get_page(url,params=None):
    r=session.get(url,params=params,timeout=30); r.raise_for_status()
    return BeautifulSoup(r.content.decode('utf-8-sig'),'html.parser')

def unique(items): return sorted({p['start']:p for p in items}.values(),key=lambda p:p['start'])
def calculate_stop(items):
    items=unique(items); result=[]
    for a,b in zip(items,items[1:]):
        if timedelta(0)<b['start']-a['start']<=timedelta(hours=8): result.append(dict(a,stop=b['start']))
    return result

def get_first_channel():
    items=[]
    for i in range(-1,DAYS+1):
        day=TODAY+timedelta(days=i)
        try:
            s=get_page('https://1tv.am/hy/schedule/'+day.strftime('%Y/%m/%d'),{'schedule':1})
            schedule=json.loads(s.select_one('script[data-page="app"]').string)['props'].get('schedule') or {}
            if schedule.get('date')!=str(day): continue
            current=day; prev=None
            for p in schedule.get('items',[]):
                clock=datetime.strptime(p['time'],'%H:%M:%S').time()
                if prev and clock<prev: current+=timedelta(days=1)
                items.append(dict(start=datetime.combine(current,clock,TZ),title=p['title'],desc=p.get('description'),image=p.get('image'))); prev=clock
        except Exception as e: print('1TV',day,e)
    return calculate_stop(items)

def get_mail_html(url):
    items=[]
    try:
        for s in get_page(url).select('script[type="application/ld+json"]'):
            try:
                data=json.loads(s.string or '[]')
                if isinstance(data,dict): data=data.get('@graph',[data])
                for p in data:
                    if not isinstance(p,dict) or p.get('@type')!='Event': continue
                    a=datetime.fromisoformat(p['startDate']).astimezone(TZ); b=datetime.fromisoformat(p['endDate']).astimezone(TZ)
                    if b>a: items.append(dict(start=a,stop=b,title=p['name'],desc=p.get('description')))
            except Exception: continue
    except Exception as e: print('Mail HTML',e)
    return unique(items)

def get_mail_channel(mid,name,city="erevan",region_id="1125"):
    url=f'https://tv.mail.ru/{city}/channel/{mid}/'; items=[]
    with requests.Session() as mail:
        mail.headers.update({'User-Agent':'Mozilla/5.0','Accept-Language':'ru-RU,ru;q=0.9,en;q=0.7'})
        try: mail.get(url,timeout=30).raise_for_status()
        except Exception as e: print(name,e); return get_mail_html(url)
        headers={'Origin':'https://tv.mail.ru','Referer':url,'X-Requested-With':'XMLHttpRequest','Accept':'application/json'}
        for i in range(-1,DAYS):
            day=TODAY+timedelta(days=i); fields={'region_id':(None,str(region_id)),'date':(None,str(day)),'channel_id':(None,str(mid))}
            try:
                r=mail.post('https://tv.mail.ru/ajax/service/channels/schedule/',headers=headers,files=fields,timeout=30)
                if r.status_code==403:
                    token=r.json().get('csrf_token')
                    if not token: break
                    headers['X-CSRF-TOKEN']=token
                    r=mail.post('https://tv.mail.ru/ajax/service/channels/schedule/',headers=headers,files=fields,timeout=30)
                if r.status_code in (401,403,429): print(name,r.status_code); break
                r.raise_for_status(); r.encoding='utf-8'; count=0
                for p in r.json().get('data',{}).get('events',[]):
                    a=datetime.fromtimestamp(int(p['start_ts']),TZ); b=datetime.fromtimestamp(int(p['stop_ts']),TZ)
                    if a.date() not in (day,day+timedelta(days=1)) or b<=a: continue
                    items.append(dict(start=a,stop=b,title=p['name'])); count+=1
                print(name,day,'Programmes:',count)
            except Exception as e: print(name,day,e)
    return unique(items) if items else get_mail_html(url)

def get_news_channel(chn='am3abr', page='News'):
    items=[]
    try:
        r=session.get('https://live.1tv.am/api/getplist.php',params={'ln':'en','chn':chn},headers={'Accept':'application/json','Referer':'https://live.1tv.am/watch/First%20Channel%20'+page},timeout=30)
        r.raise_for_status(); r.encoding='utf-8'; data=r.json()
        if data.get('status')!='OK': return []
        for p in data.get('data',[]):
            try:
                title=p.get('name_armenian') or p.get('name') or p.get('name_russian')
                if title: items.append(dict(start=datetime.fromtimestamp(int(p['utctime']),TZ),title=title,image=p.get('hdposterurl') or p.get('sdposterurl')))
            except Exception as e: print(chn,'event',e)
    except Exception as e: print(chn,e)
    return calculate_stop(items)

def flight(text):
    chunks=[]; decoder=json.JSONDecoder()
    for s in BeautifulSoup(text,'html.parser').find_all('script'):
        t=s.string or s.get_text()
        for m in re.finditer(r'self\.__next_f\.push\(',t):
            try:
                d,_=decoder.raw_decode(t[m.end():].lstrip())
                if isinstance(d,list) and len(d)>1 and d[0]==1 and isinstance(d[1],str): chunks.append(d[1])
            except Exception: continue
    return ''.join(chunks)

def values(text,key):
    for m in re.finditer(r'"'+re.escape(key)+r'"\s*:\s*',text):
        try: yield json.JSONDecoder().raw_decode(text[m.end():])[0]
        except ValueError: continue

def fast_events(events):
    items=[]
    for p in events:
        try:
            a=datetime.fromtimestamp(int(p['start'])/1000,TZ); b=datetime.fromtimestamp(int(p['end'])/1000,TZ); title=fix_encoding(str(p.get('title') or ''))
            if title and b>a: items.append(dict(start=a,stop=b,title=title))
        except Exception as e: print('Fast event',e)
    return unique(items)

def parse_fast(text,key):
    result={k:[] for k in FAST}
    for s in values(text,'schedule'):
        if isinstance(s,dict) and isinstance(s.get('programs'),list): result[key].extend(fast_events(s['programs']))
    for channels in values(text,'otherChannels'):
        if not isinstance(channels,list): continue
        for c in channels:
            if not isinstance(c,dict): continue
            k=(c.get('href') or '').rstrip('/').split('/')[-1]
            if k in result and isinstance(c.get('programs'),list): result[k].extend(fast_events(c['programs']))
    return {k:unique(v) for k,v in result.items()}

def get_fast_channels(required=None):
    result={k:[] for k in FAST}; end=datetime.combine(TODAY+timedelta(days=DAYS),datetime.min.time(),TZ)
    required = set(FAST if required is None else required)
    for k in FAST:
        if k not in required: continue
        if result[k] and max(p['stop'] for p in result[k])>=end: continue
        url='https://fasttv.am/hy/fast-sports/'+k
        for rsc in (False,True):
            try:
                r=session.get(url,params={'_rsc':'epg'} if rsc else None,headers={'RSC':'1','Accept':'text/x-component','Referer':url} if rsc else {'Accept':'text/html,application/xhtml+xml'},timeout=30)
                r.raise_for_status(); text=r.content.decode('utf-8-sig')
                data=parse_fast(flight(text),k) if not rsc else parse_fast(text,k)
                if not any(data.values()): data=parse_fast(text,k) if not rsc else parse_fast(flight(text),k)
                if any(data.values()):
                    for key,v in data.items(): result[key]=unique(result[key]+v)
                    break
            except Exception as e: print(k,e)
    return result

def parse_antifriz(soup,day):
    active=soup.select_one('ul.nav-pills a.active[href*="date="]')
    if not active or active.get('href','').split('date=')[-1]!=str(day): return []
    items=[]; current=day; previous=None
    for row in soup.select('ul.list-group.mt-2 > li.list-group-item'):
        clock=row.select_one('strong')
        if not clock: continue
        try: t=datetime.strptime(clock.get_text(strip=True),'%H:%M').time()
        except ValueError: continue
        if previous is not None and t<previous: current+=timedelta(days=1)
        previous=t
        desc=' '.join(p.get_text(' ',strip=True) for p in row.select('p')).strip()
        clock.extract()
        for p in row.select('p'): p.decompose()
        title=' '.join(row.get_text(' ',strip=True).split())
        if title: items.append(dict(start=datetime.combine(current,t,ANTI_TZ).astimezone(TZ),title=title,desc=desc))
    return items

def get_antifriz(slug):
    items=[]; url='https://antifriz.tv/tv-guide/'+slug
    for i in range(-1,DAYS+1):
        day=TODAY+timedelta(days=i)
        try:
            r=session.get(url,params={'date':str(day)},timeout=20)
            if r.status_code in (403,429): print('AntiFriz access limited',r.status_code); break
            r.raise_for_status()
            rows=parse_antifriz(BeautifulSoup(r.content.decode('utf-8-sig'),'html.parser'),day)
            items.extend(rows); print(slug,day,'Programmes:',len(rows))
        except Exception as e: print(slug,day,e)
        finally:
            import time; time.sleep(0.5)
    return calculate_stop(items)

DELTA_WEEKDAYS = ('MONDAY','TUESDAY','WEDNESDAY','THURSDAY','FRIDAY','SATURDAY','SUNDAY')
DELTA_MONTHS = ('Հունվար','Փետրվար','Մարտ','Ապրիլ','Մայիս','Հունիս','Հուլիս','Օգոստոս','Սեպտեմբեր','Հոկտեմբեր','Նոյեմբեր','Դեկտեմբեր')

def parse_delta(soup, day):
    active = soup.select_one('.shedule_day_month.activeDay')
    link = soup.select_one('.shedule_week_days a:has(.activeDay)')
    expected = f'{DELTA_MONTHS[day.month-1]} {day.day}'
    if not active or active.get_text(' ', strip=True).casefold() != expected.casefold():
        return []
    if not link or 'weekDay='+DELTA_WEEKDAYS[day.weekday()] not in link.get('href',''):
        return []
    items = []
    for row in soup.select('tbody#b01 tr'):
        cells = row.find_all('td', recursive=False)
        if len(cells) != 2: continue
        try: clock = datetime.strptime(cells[0].get_text(strip=True), '%H:%M').time()
        except ValueError: continue
        title = cells[1].get_text(' ', strip=True)
        if title: items.append(dict(start=datetime.combine(day, clock, TZ), title=title))
    return unique(items)

def get_delta():
    items = []
    url = 'http://www.deltatv.am/programScheduled'
    for i in range(-1, DAYS+1):
        day = TODAY + timedelta(days=i)
        try:
            r = session.get(url, params={'channelName':'Դելտա-TV','weekDay':DELTA_WEEKDAYS[day.weekday()]}, timeout=25)
            if r.status_code in (401,403,429):
                print('Delta TV access limited', r.status_code); break
            r.raise_for_status()
            rows = parse_delta(BeautifulSoup(r.content.decode('utf-8-sig'),'html.parser'), day)
            items.extend(rows)
            print('Delta TV official', day, 'Programmes:', len(rows))
        except Exception as e: print('Delta TV official', day, e)
    return calculate_stop(items)

def get_boon():
    # AntiFriz lists Boon under the old Nor Hayastan name.
    return get_antifriz('nor-hayastan-am-hd-orig')


def parse_tsayg(soup):
    items = []
    for row in soup.select('.xw-day .show[data-s][data-e]'):
        try:
            start = datetime.fromtimestamp(int(row['data-s']), TZ)
            stop = datetime.fromtimestamp(int(row['data-e']), TZ)
            name = row.select_one('.show-b b')
            title = name.get_text(' ', strip=True) if name else ''
            desc = row.select_one('.xw-desc')
            if title and title.casefold() not in {'ծրագիրը բացակայում է', 'программа отсутствует'} and stop > start:
                items.append(dict(start=start, stop=stop, title=title,
                                  desc=desc.get_text(' ', strip=True) if desc else None,
                                  image=None))
        except (ValueError, OverflowError, OSError) as e:
            print('Tsayg event:', e)
    return unique(items)


def get_tvmost(slug):
    items = []
    for i in range(-1, DAYS):
        day = TODAY + timedelta(days=i)
        url = f'https://tvmost.net/tv/am/{slug}/programma/{day}/'
        try:
            soup = get_page(url)
            rows = parse_tsayg(soup)
            items.extend(rows)
            print(slug, day, 'Programmes:', len(rows))
        except Exception as e:
            print(slug, day, e)
    return unique(items)


def load_old():
    result={k:[] for k in CHANNELS}
    if not os.path.exists('epg.xml'): return result
    try:
        for p in ET.parse('epg.xml').getroot().findall('programme'):
            k=p.get('channel')
            if k not in result: continue
            a=datetime.strptime(p.get('start'),'%Y%m%d%H%M%S %z').astimezone(TZ); b=datetime.strptime(p.get('stop'),'%Y%m%d%H%M%S %z').astimezone(TZ)
            icon=p.find('icon'); title=p.findtext('title') or ''; desc=p.findtext('desc')
            if k in FAST: title=fix_encoding(title); desc=fix_encoding(desc)
            result[k].append(dict(start=a,stop=b,title=title,desc=desc,image=icon.get('src') if icon is not None else None))
    except Exception as e: print('Old EPG',e)
    return result

def parse_gisher(soup, today):
    items = []
    for tab in soup.select('.schedule-tab-content'):
        match = next((re.fullmatch(r'schedule-day-(\d{2})-(\d{2})', c) for c in tab.get('class', []) if re.fullmatch(r'schedule-day-(\d{2})-(\d{2})', c)), None)
        if not match: continue
        day = next((today + timedelta(days=i) for i in range(-1, DAYS+1) if (today + timedelta(days=i)).strftime('%d-%m') == match.group(1)+'-'+match.group(2)), None)
        if day is None: continue
        current = day; previous = None
        for row in tab.select('.tvcrgrd, dl.schedule-rows'):
            clock = row.select_one('.tvcrgrt, .schedule-time'); name = row.select_one('.tvcrgra, dd .title')
            if not clock or not name: continue
            try: t = datetime.strptime(clock.get_text(strip=True), '%H:%M').time()
            except ValueError: continue
            if previous is not None and t < previous: current += timedelta(days=1)
            previous = t
            title = ' '.join(name.get_text().split())
            if title: items.append(dict(start=datetime.combine(current,t,TZ), title=title))
    return calculate_stop(items)


def get_gisher(slug):
    try:
        soup = get_page('https://gisher.me/services/armtv.html', {'tv':slug, 'nlang':'am'})
        items = parse_gisher(soup, TODAY)
        print('Gisher', slug, 'Programmes:', len(items))
        return items
    except Exception as e:
        print('Gisher', slug, e)
        return []


CARTOONITO_URL = 'https://programma-peredach.com/kanal_boomerang/'


def parse_cartoonito(soup, day):
    city = soup.select_one('#cityData .title')
    if not city or city.get_text(strip=True) != 'Ереван':
        raise ValueError('Cartoonito: expected Yerevan timezone')
    active = soup.select_one('.weekNavItem.active .line2 .case1')
    months = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
    actual = ' '.join(active.get_text(' ', strip=True).lower().split()) if active else ''
    expected = f'{day.day} {months[day.month-1]}'
    if actual != expected:
        raise ValueError(f'unexpected schedule date: expected {expected}, got {actual or "missing"}')
    items = []; current = day; previous = None
    for row in soup.select('.pItems .pItem.simple'):
        clock = row.select_one('.time'); name = row.select_one('.title .primary')
        if not clock or not name: continue
        try: t = datetime.strptime(clock.get_text(strip=True), '%H:%M').time()
        except ValueError: continue
        if previous is not None and t < previous: current += timedelta(days=1)
        previous = t
        title = name.get_text(' ', strip=True).rstrip(':')
        episode = row.select_one('.title .secondary')
        if title:
            items.append(dict(start=datetime.combine(current,t,TZ), title=title,
                              desc=episode.get_text(' ', strip=True) if episode else None))
    return items


def get_cartoonito(url=CARTOONITO_URL, label="Cartoonito"):
    items = []
    try:
        # Select Yerevan using the site's public city page and session cookies.
        get_page('https://programma-peredach.com/erevan/')
    except Exception as e:
        print(label, 'city:', e)
    for i in range(-1, DAYS+1):
        day = TODAY + timedelta(days=i)
        suffix = day.strftime('na_%d-%m-%Y/')
        try:
            rows = parse_cartoonito(get_page(url + suffix), day)
            items.extend(rows)
            print(label, day, 'Programmes:', len(rows))
        except Exception as e:
            print(label, day, e)
    return calculate_stop(items)


FASHIONBOX_URL = 'https://programma-peredach.com/kanal_fashionbox-hd/'
HGTV_URL = 'https://programma-peredach.com/kanal_hgtv/'

ARTN_URL = 'https://www.ontvtonight.com/guide/listings/channel/3651659075/artn-tv.html'
# Provisional source timezone: verify against live ARTN broadcast.
ARTN_TZ = ZoneInfo('America/Los_Angeles')

def parse_artn(soup, day):
    selected = soup.select_one('#dateselected option[selected]')
    if not selected or selected.get('value') != str(day):
        return []
    items = []
    for row in soup.select('#channel-schedule tbody tr'):
        clock = row.select_one('.ott-channel-time')
        name = row.select_one('.ott-channel-show__title')
        if not clock or not name: continue
        try:
            t = datetime.strptime(clock.get_text(strip=True).upper(), '%I:%M %p').time()
        except ValueError: continue
        title = name.get_text(' ', strip=True)
        meta = row.select_one('.ott-channel-show__meta')
        if title:
            items.append(dict(start=datetime.combine(day, t, ARTN_TZ).astimezone(TZ), title=title, desc=meta.get_text(' ', strip=True) if meta else None))
    return unique(items)

def get_artn():
    items = []
    for i in range(-1, DAYS+1):
        day = TODAY + timedelta(days=i)
        try:
            rows = parse_artn(get_page(ARTN_URL, {'dt': str(day)}), day)
            items.extend(rows)
            print('ARTN', day, 'Programmes:', len(rows))
        except Exception as e:
            print('ARTN', day, e)
    return calculate_stop(items)

MOBI_API = 'https://kcell.server-api.lfstrm.tv/epg/v2/schedules/000009742/'
MOBI_URL = 'https://mobikino.kz/channels/6b059d54b4a69b71e880cf6f/program'

def parse_mobikino(data):
    items = []
    for page in data.get('pagesWithEvents', []):
        for event in page.get('events', []):
            try:
                a = datetime.fromisoformat(event['scheduledFor']['begin'].replace('Z', '+00:00')).astimezone(TZ)
                b = datetime.fromisoformat(event['scheduledFor']['end'].replace('Z', '+00:00')).astimezone(TZ)
                title = event['title'].strip()
                if title and b > a:
                    items.append(dict(start=a, stop=b, title=title, desc=event.get('eventDescriptionMedium'), image=event.get('logoUrl')))
            except (KeyError, ValueError, TypeError, AttributeError):
                continue
    return unique(items)

ENGLISH_API = 'https://kcell.server-api.lfstrm.tv/epg/v2/schedules/000008054/'
ENGLISH_URL = 'https://mobikino.kz/channels/559ee75878d7270195008a87/program'

PLANB_API = 'https://kcell.server-api.lfstrm.tv/epg/v2/schedules/000007625/'
PLANB_URL = 'https://mobikino.kz/channels/67091cee8c8dfd7e8ed127ac/program'

def get_mobikino(api=MOBI_API, url=MOBI_URL, label='MobiKino Цветняшки'):
    items = []
    begin = datetime.combine(TODAY, datetime.min.time(), TZ)
    end = begin + timedelta(days=DAYS)
    params = {'app.version':'3.9.13', 'app.hash':'1ff0e3a4', 'app.buildDate':'1777986982000', 'app.id':'sequoia', 'app.buildType':'portal', 'app.whitelabel':'kcell', 'app.hostname':'', 'app.env':'', 'device.type':'pc', 'device.brand':'pc', 'device.model':'none', 'device.drm':'wvm'}
    try:
        with requests.Session() as s:
            s.headers.update({'User-Agent':'Mozilla/5.0', 'Accept':'application/json', 'Origin':'https://mobikino.kz', 'Referer':url})
            r = s.get(api+'index', params=params, timeout=30)
            r.raise_for_status()
            pages = []
            for p in r.json().get('pages', []):
                a = datetime.fromisoformat(p['coveredInterval']['begin'].replace('Z','+00:00'))
                b = datetime.fromisoformat(p['coveredInterval']['end'].replace('Z','+00:00'))
                if b > begin and a < end:
                    pages.append(p['pageId'])
            covered = set()
            for pid in pages:
                if pid in covered: continue
                try:
                    r = s.get(api+'spread', params=dict(params, centralPageId=pid), timeout=30)
                    if r.status_code in (401,403,429):
                        print(label, 'HTTP', r.status_code); break
                    r.raise_for_status()
                    data = r.json()
                    items.extend(parse_mobikino(data))
                    covered.update(p['pageId'] for p in data.get('pagesWithEvents', []) if 'pageId' in p)
                except Exception as e:
                    print(label, pid, e)
    except Exception as e:
        print(label, 'index:', e)
    result = unique(items)
    print(label, 'Programmes:', len(result))
    return result

# A full update runs every Monday (Yerevan); other days use cached coverage.
# The three live.1tv.am feeds often have a short horizon.
DAILY_CHANNELS = {'am3abr', '1tvinternational.am', '1tvamerica.am'}
MIN_COVERAGE = timedelta(hours=48)
MAX_GAP = timedelta(minutes=15)
MAX_TOTAL_GAP = timedelta(minutes=30)


def has_enough_schedule(items, now):
    """Check coverage from now to +48h; small broadcast gaps are tolerated."""
    target = now + MIN_COVERAGE
    cursor = now
    total_gap = timedelta(0)
    for p in sorted(items, key=lambda p: p['start']):
        a, b = p['start'], p['stop']
        if b <= cursor or b <= a or not p.get('title'):
            continue
        if a > cursor:
            gap = min(a, target) - cursor
            if gap > MAX_GAP:
                return False
            total_gap += gap
            if total_gap > MAX_TOTAL_GAP:
                return False
        # Require a real programme to reach the end, not an isolated later entry.
        if a >= target:
            return False
        cursor = max(cursor, b)
        if cursor >= target:
            return True
    return False


def collect_sources(old, now, force_full=False):
    full = force_full or now.weekday() == 0
    needed = {k for k in CHANNELS
              if full or k in DAILY_CHANNELS or not has_enough_schedule(old[k], now)}
    print('Update mode:', 'FULL' if full else 'SMART')
    print('Channels to fetch:', len(needed), 'of', len(CHANNELS))
    print('Channels from cache:', len(CHANNELS) - len(needed))
    for k in CHANNELS:
        if k not in needed:
            print('CACHE:', CHANNELS[k], '(48h coverage)')
    # Store functions, not results: no request until a channel needs an update.
    fetchers = {
        '1tv.am': lambda: get_first_channel(),
        'armenia.tv': lambda: get_gisher('armenia'),
        'am3abr': lambda: get_news_channel(),
        'atv.am': lambda: get_mail_channel('2944', 'ATV'),
        'kentron.am': lambda: get_mail_channel('2788', 'Kentron'),
        'norhayastan.am': lambda: get_mail_channel('2862', 'Նոր Հայաստան HD'),
        'artn.am': lambda: get_artn(),
        'usarmenia.am': lambda: get_mail_channel('2943', 'USArmenia'),
        '1tvinternational.am': lambda: get_news_channel('am2abr', 'International'),
        '1tvamerica.am': lambda: get_news_channel('am4abr', 'America'),
        '5tv.am': lambda: get_gisher('ararat-tv'),
        'delta.am': lambda: get_delta(),
        'boon.am': lambda: get_boon(),
        'tsayg.am': lambda: get_tvmost('tsayg'),
        'syunik.am': lambda: get_tvmost('syunik-tv'),
        'fortuna.am': lambda: get_tvmost('fortuna-tv'),
        'ararat.am': lambda: get_tvmost('ararat-tv'),
        'tavush.am': lambda: get_tvmost('tavush-tv'),
        'lori.am': lambda: get_tvmost('lori-tv'),
        'shoghakat.am': lambda: get_gisher('shoghakat-tv'),
        'h2.am': lambda: get_tvmost('h2'),
        'shant.am': lambda: get_tvmost('shant'),
        'shantgyumri.am': lambda: get_tvmost('shant-gyumri'),
        'yerkirmedia.am': lambda: get_tvmost('yerkir-media'),
        'noyantapan.am': lambda: get_tvmost('noyan-tapan'),
        'alphanews.am': lambda: get_tvmost('alpha-news'),
        'geghama.am': lambda: get_tvmost('geghama-tv'),
        'abn.am': lambda: get_tvmost('abn'),
        '5tvplus.am': lambda: get_gisher('5tv-plus'),
        'cineman.am': lambda: get_tvmost('kinoman'),
        'bazmots.am': lambda: get_tvmost('bazmots'),
        'khaghaliq.am': lambda: get_tvmost('khaghaliq'),
        'atvtava.am': lambda: get_tvmost('tava-tv'),
        'fitness.am': lambda: get_tvmost('fitness'),
        'lifehack.am': lambda: get_tvmost('lifehack'),
        'haytv.am': lambda: get_tvmost('hay-tv'),
        'muzzon.am': lambda: get_tvmost('muzzon'),
        'armeniapremium.am': lambda: get_tvmost('armenia-premium'),
        'haykino.am': lambda: get_tvmost('hay-kino'),
        'jantv.am': lambda: get_tvmost('jan-tv'),
        'sineman.am': lambda: get_tvmost('sineman'),
        'tuntunik.am': lambda: get_tvmost('tuntunik'),
        'comedy.am': lambda: get_tvmost('komedi'),
        'armtoon.am': lambda: get_gisher('armtoon'),
        'cartoonito.hd': lambda: get_cartoonito(),
        'fashionbox.hd': lambda: get_cartoonito(FASHIONBOX_URL, 'FashionBox'),
        'hgtv.hd': lambda: get_cartoonito(HGTV_URL, 'HGTV'),
        'luxury.hd': lambda: get_mail_channel('2860', 'Luxury HD'),
        'cctv4.hd': lambda: get_mail_channel('2202', 'CCTV-4 HD', 'moskva', '70'),
        'nano.hd': lambda: get_mail_channel('2396', 'NANO HD'),
        'songtvarmenia.hd': lambda: get_mail_channel('2026', 'SongTV Armenia HD'),
        'songtvrussia.hd': lambda: get_mail_channel('2486', 'SongTV Russia HD'),
        'cvetnyashki.tv': lambda: get_mobikino(),
        'englishclub.hd': lambda: get_mobikino(ENGLISH_API, ENGLISH_URL, 'English Club'),
        'planb.hd': lambda: get_mobikino(PLANB_API, PLANB_URL, 'Plan B HD'),
    }
    fetchers.update({k: lambda slug=slug: get_antifriz(slug)
                     for k, (_, slug) in ANTI.items()})
    assert set(fetchers) | set(FAST) == set(CHANNELS), 'Missing channel source'
    fresh = {}
    fast_needed = needed.intersection(FAST)
    if fast_needed:
        try:
            result = get_fast_channels(fast_needed)
            for k in fast_needed:
                fresh[k] = result.get(k, [])
        except Exception as e:
            print('Fast Sports: cached schedule preserved:', e)
    for k, fetch in fetchers.items():
        if k not in needed:
            continue
        try:
            print('FETCH:', CHANNELS[k])
            fresh[k] = fetch() or []
            if not fresh[k]:
                print('WARNING:', CHANNELS[k], 'no fresh data; using cache')
        except Exception as e:
            print('WARNING:', CHANNELS[k], 'source failed; using cache:', e)
    return fresh


def main(force_full=False):
    global TODAY
    now = datetime.now(TZ)
    TODAY = now.date()
    old=load_old(); tv=ET.Element('tv',{'generator-info-name':'Armenia EPG'})
    for k,name in CHANNELS.items(): ET.SubElement(ET.SubElement(tv,'channel',{'id':k}),'display-name').text=name
    sources = collect_sources(old, now, force_full)
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'cartoonito.hd'), 'url').text = CARTOONITO_URL + 'na_segodnya/'
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'fashionbox.hd'), 'url').text = FASHIONBOX_URL + 'na_segodnya/'
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'hgtv.hd'), 'url').text = HGTV_URL + 'na_segodnya/'
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'artn.am'), 'url').text = ARTN_URL
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'luxury.hd'), 'url').text = 'https://tv.mail.ru/erevan/channel/2860/'
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'cctv4.hd'), 'url').text = 'https://tv.mail.ru/moskva/channel/2202/'
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'nano.hd'), 'url').text = 'https://tv.mail.ru/erevan/channel/2396/'
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'songtvarmenia.hd'), 'url').text = 'https://tv.mail.ru/erevan/channel/2026/'
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'songtvrussia.hd'), 'url').text = 'https://tv.mail.ru/erevan/channel/2486/'
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'cvetnyashki.tv'), 'url').text = MOBI_URL
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'englishclub.hd'), 'url').text = ENGLISH_URL
    ET.SubElement(next(c for c in tv.findall('channel') if c.get('id') == 'planb.hd'), 'url').text = PLANB_URL
    begin=datetime.combine(TODAY,datetime.min.time(),TZ); end=begin+timedelta(days=DAYS); total=0
    for k in CHANNELS:
        fresh=sources.get(k,[]); items=list(fresh)
        for p in old[k]:
            if p['stop']>begin and not any(p['start']<n['stop'] and p['stop']>n['start'] for n in fresh): items.append(p)
        count=0; days=set()
        for p in unique(items):
            a,b=p['start'],p['stop']; title=fix_encoding(p['title']) if k in FAST else p['title']
            if b<=begin or a>=end or b<=a or not title: continue
            node=ET.SubElement(tv,'programme',{'start':a.strftime('%Y%m%d%H%M%S %z'),'stop':b.strftime('%Y%m%d%H%M%S %z'),'channel':k})
            lang='hy' if re.search(r'[\u0530-\u058F]',title) else 'ru' if re.search(r'[А-Яа-яЁё]',title) else 'en'
            ET.SubElement(node,'title',{'lang':lang}).text=title
            if p.get('desc'): ET.SubElement(node,'desc',{'lang':lang}).text=p['desc']
            if p.get('image'): ET.SubElement(node,'icon',{'src':p['image']})
            day=max(a,begin).date(); last=(min(b,end)-timedelta(seconds=1)).date()
            while day<=last: days.add(day); day+=timedelta(days=1)
            count+=1
        print(k,'Programmes:',count,'Available days:',', '.join(map(str,sorted(days))))
        if not count: print('WARNING: No programmes for',k)
        total+=count
    if not total: raise RuntimeError('No programmes; old EPG preserved')
    ET.indent(tv,space='  '); ET.ElementTree(tv).write('epg.xml.tmp',encoding='utf-8',xml_declaration=True); ET.parse('epg.xml.tmp'); os.replace('epg.xml.tmp','epg.xml')
    print('XML encoding: UTF-8'); print('Total channels:',len(CHANNELS)); print('Total programmes:',total); print('EPG successfully generated')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Armenia EPG')
    parser.add_argument('--full', action='store_true', help='Refresh all channels')
    args = parser.parse_args()
    main(force_full=args.full)
