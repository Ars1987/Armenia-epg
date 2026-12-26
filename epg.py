
    
  
import requests, json, os, re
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
