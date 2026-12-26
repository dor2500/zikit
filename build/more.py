"""The big second collection: other systems, colour schemes and moods. One line per look; layout, wallpaper, buttons and menu all follow from it.
themes.py calls add_all(); moredraw.py draws the pictures."""
lum=lambda c:sum(int(c[i:i+2],16)*k for i,k in((1,.299),(3,.587),(5,.114)))
def mixc(a,b,t): return '#'+''.join('%02x'%round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in(1,3,5))
# id, name, family, year, description, [background, panel, text, accent, second colour], layout, launcher, (wallpaper kind, its seed), folder icons, font
DE,OLD,CO,MO='linux','retro','colors','mood'
ROWS=[
 # ---------------------------------------------------------------- Linux and BSD
 ('opensuse','openSUSE',DE,2024,'Plasma כהה בירוק זיקית',['#0c1f1a','#173f34','#e8fff4','#73ba25','#35b9ab'],'float','menu',('ribbons',71),'green','Noto Sans'),
 ('endeavour','EndeavourOS',DE,2024,'סגול־ורוד של שקיעה בחלל',['#1b1330','#2a1f47','#f3e9ff','#7f3fbf','#ff7f7f'],'float','menu',('peaks',72),'violet','Noto Sans'),
 ('garuda','Garuda Linux',DE,2024,'ניאון על שחור, לגיימרים',['#0b0b17','#171730','#e6f1ff','#ff3c7d','#00e1ff'],'dock','grid',('neon',73),'violet','Fira Sans'),
 ('nobara','Nobara',DE,2024,'Fedora לגיימרים, אפור ולבן',['#141416','#232327','#f4f4f5','#9aa0ab','#ffffff'],'panel','menu',('bubbles',74),'adwaita','Noto Sans'),
 ('mx','MX Linux',DE,2024,'Xfce עם סרגל אנכי משמאל',['#12171f','#1f2733','#e4eaf2','#4b8bbf','#9db7cf'],'left','menu',('lowpoly',75),'blue','Noto Sans'),
 ('solus','Solus Budgie',DE,2024,'Budgie נקי עם סרגל תחתון',['#16202e','#22324a','#eef4ff','#5294e2','#a8c9f5'],'panel','menu',('hills',76),'blue','Noto Sans'),
 ('tails','Tails',DE,2024,'פשוט, סגול ופרטי',['#2b1642','#3d2060','#f4ecff','#9b59d0','#56347c'],'top','menu',('ribbons',77),'violet','Cantarell'),
 ('rocky','Rocky Linux',DE,2024,'GNOME של שרתים, ירוק עמוק',['#0a1f18','#14352a','#e9fff6','#10b981','#0b7a55'],'gnome','grid',('peaks',78),'teal','Cantarell'),
 ('alma','AlmaLinux',DE,2024,'כחול כהה עם נגיעות צבע',['#0a1a2f','#12294a','#eaf4ff','#0a87d6','#ffb400'],'gnome','grid',('bubbles',79),'blue','Cantarell'),
 ('redhat','Red Hat Enterprise Linux',DE,2025,'GNOME באדום ושחור',['#151515','#262626','#f5f5f5','#ee0000','#a30000'],'gnome','grid',('ribbons',80),'adwaita','Red Hat Text'),
 ('centos','CentOS',DE,2021,'GNOME קלאסי עם שני סרגלים',['#262577','#1b1b4b','#ffffff','#9ccd2a','#efa724'],'classic2','menu',('lowpoly',81),'indigo','Cantarell'),
 ('nixos','NixOS',DE,2024,'פתיתי שלג בכחול קר',['#111a2c','#1c2b49','#e7f0ff','#7ebae4','#5277c3'],'tiling','menu',('snow',82),'blue','JetBrains Mono'),
 ('gentoo','Gentoo',DE,2024,'סגול כסוף לחובבי הידור',['#221d38','#342c56','#efeaff','#7a6fc0','#dddaec'],'panel','menu',('hills',83),'violet','Noto Sans'),
 ('void','Void Linux',DE,2024,'מינימליזם בירוק זית',['#10160f','#1c261a','#e4efdf','#478061','#abc2ab'],'tiling','menu',('rings',84),'green','Cascadia Mono'),
 ('alpine','Alpine Linux',DE,2024,'הרים כחולים וסרגל דק',['#0c1c2c','#12304c','#e6f3ff','#0d9bd8','#7cc6ea'],'thin','menu',('peaks',85),'darkcyan','Noto Sans'),
 ('slackware','Slackware',DE,2022,'KDE הוותיק, אפור־כחול',['#1c2230','#2c364a','#eef2fa','#6c8ebf','#aab7cf'],'panel','menu',('weave',86),'indigo','Noto Sans'),
 ('cachyos','CachyOS',DE,2025,'מהיר, שחור וטורקיז',['#07130f','#0f241d','#dffff4','#00d6a3','#00a0d6'],'float','menu',('neon',87),'teal','Inter'),
 ('kubuntu','Kubuntu',DE,2024,'Ubuntu עם Plasma כחול',['#0b2a44','#123c5f','#eaf6ff','#0079c1','#48b4f0'],'float','menu',('hills',88),'blue','Noto Sans'),
 ('xubuntu','Xubuntu',DE,2024,'Xfce קליל עם סרגל עליון',['#0f2744','#1a3a62','#ecf4ff','#0044aa','#4f9be8'],'thin','menu',('ribbons',89),'blue','Noto Sans'),
 ('lubuntu','Lubuntu',DE,2024,'LXQt בסיסי ומהיר',['#0a2540','#0f3458','#eaf4ff','#0068c8','#66b2ff'],'panel','menu',('lowpoly',90),'breeze','Ubuntu'),
 ('mate','Ubuntu MATE',DE,2024,'שני סרגלים וירוק רענן',['#22301b','#2f3e26','#f1f8ea','#87a556','#c2dd96'],'classic2','menu',('hills',91),'green','Ubuntu'),
 ('neon','KDE neon',DE,2024,'Plasma הכי חדש, טורקיז זוהר',['#081a22','#0e2c38','#e2fbff','#20a6a4','#4fe0d8'],'float','menu',('neon',92),'cyan','Noto Sans'),
 ('raspberry','Raspberry Pi OS',DE,2024,'סרגל עליון בהיר ופטל אדום',['#f4f4f6','#ffffff','#2a2a2e','#c51a4a','#75a928'],'thin','menu',('bubbles',93),'adwaita','Noto Sans'),
 ('parrot','Parrot OS',DE,2024,'טורקיז־ירוק לחוקרי אבטחה',['#0b1a1f','#122a31','#e0fbff','#05eed4','#1f8ea0'],'classic2','menu',('lowpoly',94),'cyan','Noto Sans'),
 ('qubes','Qubes OS',DE,2024,'קוביות כחולות וסרגל עליון',['#10192b','#1a2947','#eaf1ff','#3874d8','#63a0ff'],'thin','menu',('cubes',95),'indigo','Noto Sans'),
 ('freebsd','FreeBSD',DE,2024,'אדום עמוק, בלי הפתעות',['#1c0d0d','#331616','#fff0ee','#ab2b28','#e96a5f'],'panel','menu',('rings',96),'deeporange','Noto Sans'),
 # ---------------------------------------------------------------- systems from another time
 ('haiku','Haiku',OLD,2024,'כותרות צהובות וסרגל אפור',['#336698','#dedede','#111111','#ffcb00','#2f6fb0'],'thin','menu',('flat',101),'yaru','Noto Sans'),
 ('nextstep','NeXTSTEP',OLD,1989,'אפור, שחור ו־Dock אנכי מימין',['#555577','#aaaaaa','#000000','#333366','#dddddd'],'right','menu',('flat',102),'indigo','Arial'),
 ('amiga','Amiga Workbench',OLD,1987,'כחול, כתום ולבן',['#0055aa','#ffffff','#000022','#ff8800','#0055aa'],'thin','menu',('checker',103),'deeporange','Consolas'),
 ('os2','OS/2 Warp',OLD,1994,'טורקיז אפרפר ומשטחים בולטים',['#4a7c8c','#cccccc','#000000','#006060','#ffffff'],'panel','menu',('weave',104),'teal','Arial'),
 ('cde','Solaris CDE',OLD,1995,'תחנת עבודה בוורוד־סגול עם לוח תחתון',['#7a5c80','#aeb2c3','#000000','#b24d7a','#5f7f9f'],'dock','menu',('weave',105),'violet','Arial'),
 ('irix','IRIX',OLD,1996,'תחנות הגרפיקה של שנות ה־90',['#3a5f7a','#b8c4b8','#101010','#9e1f3f','#5a8f8a'],'left','menu',('spheres',106),'darkcyan','Arial'),
 ('webos','Palm webOS',OLD,2009,'שחור, עגול וזוהר עדין',['#0e1116','#1d222b','#f3f6fb','#ff6a2a','#4aa3df'],'dock','grid',('bubbles',107),'deeporange','Open Sans'),
 ('dos','מסוף DOS',OLD,1988,'כחול של תוכנות DOS וטקסט לבן',['#0000a8','#0000a8','#ffffff','#55ffff','#ffff55'],'thin','menu',('flat',108),'blue','Consolas'),
 ('c64','קומודור 64',OLD,1982,'מסך ההפעלה הסגול־כחול',['#40318d','#40318d','#d3ccff','#a59be8','#7869c4'],'thin','menu',('frame',109),'indigo','Consolas'),
 ('fourgreens','ארבעה ירוקים',OLD,1989,'מסך של קונסולת כיס, בארבעה גוונים',['#9bbc0f','#8bac0f','#0f380f','#306230','#0f380f'],'panel','menu',('pixels',110),'green','Consolas'),
 # ---------------------------------------------------------------- well-known colour schemes
 ('dracula','Dracula',CO,2013,'סגול, ורוד וירוק על רקע ערפדי',['#282a36','#21222c','#f8f8f2','#bd93f9','#ff79c6'],'tiling','menu',('ribbons',121),'violet','JetBrains Mono'),
 ('nord','Nord',CO,2016,'כחולים ארקטיים שקטים',['#2e3440','#3b4252','#eceff4','#88c0d0','#81a1c1'],'tiling','menu',('peaks',122),'darkcyan','Inter'),
 ('latte','Catppuccin Latte',CO,2021,'פסטל בהיר וחמים',['#eff1f5','#e6e9ef','#4c4f69','#8839ef','#ea76cb'],'dock','grid',('hills',123),'violet','Inter'),
 ('frappe','Catppuccin Frappé',CO,2021,'פסטל על אפור־כחול',['#303446','#292c3c','#c6d0f5','#ca9ee6','#8caaee'],'dock','grid',('ribbons',124),'indigo','Inter'),
 ('macchiato','Catppuccin Macchiato',CO,2021,'פסטל על כחול לילה',['#24273a','#1e2030','#cad3f5','#8aadf4','#f5bde6'],'float','menu',('hills',125),'blue','Inter'),
 ('mocha','Catppuccin Mocha',CO,2021,'הגרסה הכהה והאהובה',['#1e1e2e','#181825','#cdd6f4','#cba6f7','#fab387'],'tiling','menu',('petals',126),'violet','JetBrains Mono'),
 ('gruvbox','Gruvbox כהה',CO,2012,'חום, כתום וצהוב של פעם',['#282828','#3c3836','#ebdbb2','#fe8019','#fabd2f'],'thin','menu',('strata',127),'deeporange','JetBrains Mono'),
 ('gruvlight','Gruvbox בהיר',CO,2012,'נייר ישן עם צבעי אדמה',['#fbf1c7','#ebdbb2','#3c3836','#d65d0e','#98971a'],'thin','menu',('strata',128),'deeporange','JetBrains Mono'),
 ('solar','Solarized כהה',CO,2011,'טורקיז עמוק שנוח לעיניים',['#002b36','#073642','#93a1a1','#268bd2','#2aa198'],'tiling','menu',('rings',129),'darkcyan','Source Code Pro'),
 ('solarlight','Solarized בהיר',CO,2011,'שמנת רגועה לאור יום',['#fdf6e3','#eee8d5','#475b62','#268bd2','#cb4b16'],'panel','menu',('rings',130),'blue','Source Code Pro'),
 ('tokyo','Tokyo Night',CO,2019,'אורות העיר בלילה',['#1a1b26','#24283b','#c0caf5','#7aa2f7','#bb9af7'],'float','menu',('city',131),'indigo','JetBrains Mono'),
 ('rosepine','Rosé Pine',CO,2020,'ורד, אורן וזהב רך',['#191724','#26233a','#e0def4','#ebbcba','#9ccfd8'],'dock','grid',('hills',132),'violet','Inter'),
 ('everforest','Everforest',CO,2019,'יער ירוק ורך',['#2d353b','#343f44','#d3c6aa','#a7c080','#83c092'],'panel','menu',('forest',133),'green','Inter'),
 ('monokai','Monokai',CO,2006,'ורוד, ירוק וצהוב על חום־שחור',['#272822','#1e1f1c','#f8f8f2','#f92672','#a6e22e'],'thin','menu',('strata',134),'deeporange','Consolas'),
 ('onedark','One Dark',CO,2015,'הצבעים של Atom',['#282c34','#21252b','#c8ccd4','#61afef','#c678dd'],'panel','menu',('lowpoly',135),'blue','Fira Code'),
 ('kanagawa','Kanagawa',CO,2021,'גלים יפניים בדיו',['#1f1f28','#2a2a37','#dcd7ba','#7e9cd8','#e6c384'],'left','menu',('waves',136),'indigo','Inter'),
 ('ayu','Ayu',CO,2016,'כחול־שחור עם ענבר',['#0b0e14','#131721','#bfbdb6','#e6b450','#39bae6'],'tiling','menu',('peaks',137),'yaru','JetBrains Mono'),
 ('nightowl','Night Owl',CO,2018,'כחול לילה לינשופים',['#011627','#0b2942','#d6deeb','#82aaff','#c792ea'],'gnome','grid',('stars',138),'blue','Inter'),
 # ---------------------------------------------------------------- moods
 ('cyberpunk','סייברפאנק',MO,2077,'עיר ניאון: צהוב, ורוד וטורקיז',['#0a0a12','#15151f','#fcee0a','#ff2a6d','#05d9e8'],'left','grid',('city',151),'violet','Cascadia Mono'),
 ('synthwave','סינת׳ווייב',MO,1984,'שמש שוקעת ורשת זוהרת',['#1a1033','#2a1b4f','#ffe9ff','#ff7edb','#36f9f6'],'dock','grid',('grid',152),'violet','Segoe UI'),
 ('vaporwave','וייפורווייב',MO,1995,'ורוד ותכלת של קניון נטוש',['#ffcfe9','#fff0f9','#4b2a63','#ff71ce','#01cdfe'],'dock','grid',('grid',153),'violet','Segoe UI'),
 ('matrix','גשם ירוק',MO,1999,'אותיות נופלות על מסך שחור',['#000000','#061006','#33ff66','#00c853','#66ff99'],'thin','menu',('rain',154),'green','Consolas'),
 ('ocean','אוקיינוס',MO,2026,'גלים בכחול עמוק',['#04263f','#0a3a5c','#e6f7ff','#1fa2e0','#5fe0d0'],'dock','grid',('waves',155),'cyan','Segoe UI'),
 ('forest','יער בערפל',MO,2026,'שכבות אורנים בבוקר קר',['#16241d','#20352a','#eaf5ec','#5fa777','#c9d9b8'],'float','menu',('forest',156),'green','Segoe UI'),
 ('sunset','שקיעה בתל אביב',MO,2026,'ים כתום וקו בניינים',['#2b1430','#46203f','#fff0e2','#ff7a3d','#ffc15e'],'panel','menu',('sea',157),'deeporange','Segoe UI'),
 ('sakura','סאקורה',MO,2026,'פריחת דובדבן, ורודה ובהירה',['#fff3f6','#ffe3ea','#5b2f3f','#e8598b','#f7a8c0'],'dock','grid',('blossom',158),'violet','Segoe UI'),
 ('space','חלל עמוק',MO,2026,'ערפילית, כוכבים ושקט',['#070914','#10142a','#e8ebff','#7c6cff','#ff8fb0'],'float','grid',('stars',159),'indigo','Segoe UI'),
 ('paper','נייר ועט',MO,2026,'לבן, דיו שחור ושום דבר מיותר',['#fbfaf6','#ffffff','#1d1d1d','#1d1d1d','#b9b3a4'],'thin','menu',('paper',160),'adwaita','Georgia'),
 ('gold','שחור וזהב',MO,2026,'חגיגי, חלק ומעט נוצץ',['#0d0c0a','#1a1814','#f4e7c3','#d4a537','#8a6a1f'],'dock','menu',('ribbons',161),'yaru','Georgia'),
 ('strawberry','תות שדה',MO,2026,'אדום מתוק עם נקודות וירוק',['#fff4f3','#ffe2e0','#4d1115','#e0263c','#4d9a3a'],'panel','menu',('fruit',162),'deeporange','Segoe UI'),
 ('coffee','בית קפה',MO,2026,'חום, קרם וקצף',['#2b1d14','#3e2b1f','#f6e9d8','#c68b59','#e6c9a8'],'gnome','menu',('strata',163),'yaru','Georgia'),
 ('snow','שלג בחרמון',MO,2026,'לבן־תכלת קר ונקי',['#eef5fb','#ffffff','#23384a','#3d8fd1','#a9cfea'],'float','menu',('snow',164),'blue','Segoe UI'),
 ('negev','חולות הנגב',MO,2026,'חול, אבן ואור חם',['#f6e7cf','#fff6e6','#4e3420','#c4682c','#e0a868'],'panel','menu',('dunes',165),'deeporange','Segoe UI'),
 ('bluewhite','כחול לבן',MO,1948,'תכלת, לבן וים',['#f5f9ff','#ffffff','#123a75','#0b4fb3','#7fb2ea'],'gnome','menu',('sea',166),'blue','Segoe UI'),
 ('lavender','לבנדר',MO,2026,'סגול רך של שדות פריחה',['#f3effb','#ffffff','#3c2f5c','#8c6fd1','#c9b8ee'],'dock','grid',('dunes',167),'violet','Segoe UI'),
 ('contrast','ניגודיות גבוהה',MO,2026,'שחור מלא, צהוב ולבן: הכי קל לקריאה',['#000000','#000000','#ffffff','#ffd800','#ffffff'],'panel','menu',('flat',168),'yaru','Segoe UI'),
]
def layout(kind,p,dark):
    bg,pan,fg,ac,a2=p; A=lambda a,c:'#'+a+c[1:]; base=dict(fg=fg,hover=A('33',ac),active=A('55',ac),indicatorColor=ac); clk='HH:mm|dd/MM/yyyy'
    top=lambda **k:{**dict(edge='top',size=30,bg=A('ff',pan),fontSize=13,left=['activities'],center=['clock'],right=['lang','status','power'],clock='d MMM  HH:mm',**base),**k}
    dock=lambda **k:{**dict(edge='bottom',dock=True,bg=A('D8',pan),border=A('40',ac),icon=48,radius=18,gap=7,margin=8,indicator='dot',center=['apps','tasks','sep','trash'],**base),**k}
    side=lambda **k:{**dict(edge='left',size=66,bg=A('F0',pan),icon=44,gap=6,indicator='dot',left=['start','tasks','sep','trash'],right=['apps'],**base),**k}
    if kind=='panel': return [dict(edge='bottom',size=46,bg=A('F4',pan),icon=32,gap=4,indicator='line',left=['start','sep','tasks'],right=['lang','status','clock'],clock=clk,fontSize=12,**base)]
    if kind=='float': return [dict(edge='bottom',size=52,margin=6,radius=12,bg=A('EE',pan),border=A('40',ac),icon=34,gap=5,indicator='line',left=['start','tasks'],right=['lang','status','clock','desktop'],clock=clk,fontSize=12,**base)]
    if kind=='thin': return [dict(edge='top',size=34,bg=A('FA',pan),icon=24,gap=3,labels=True,indicator='line',left=['start','sep','tasks'],right=['lang','status','clock','power'],clock='HH:mm',**base)]
    if kind=='tiling': return [dict(edge='top',size=44,margin=6,radius=12,bg=A('EC',bg),border=A('66',ac),icon=24,gap=3,indicator='dot',fontSize=12,left=['start','tasks'],center=['clock'],right=['lang','status','power'],clock='HH:mm  ·  ddd d MMM',**base)]
    if kind=='top': return [top(left=['start','activities'])]
    if kind=='gnome': return [top(bold=True),dock(center=['tasks','sep','apps'])]
    if kind=='dock': return [top(left=['logo','appname','menus'],center=[],right=['lang','status','search','clock'],clock='ddd d MMM  HH:mm',bg=A('E6',pan)),dock(magnify=.4)]
    if kind=='left': return [top(left=['appname'],center=[],right=['lang','status','clock','power']),side()]
    if kind=='right': return [top(left=['logo','menus'],center=[],right=['lang','status','clock']),side(edge='right',size=70,icon=48,gap=5,tile=A('40',a2),left=['start','tasks'],right=['trash'])]
    if kind=='classic2': return [top(left=['launchpad','appname','menus'],center=[],right=['lang','status','clock','power']),dict(edge='bottom',size=36,bg=A('FA',pan),icon=24,gap=3,labels=True,indicator='line',left=['start','tasks'],right=['trash','desktop'],**base)]
    raise KeyError(kind)
def add_all(add,cap,LEFT,RIGHT,MID,shell):
    for id,name,fam,year,desc,p,lay,lau,wall,icons,font in ROWS:
        bg,pan,fg,ac,a2=p; dark=lum(pan)<128; pack={'float':'kde','classic2':'mint','panel':'mint'}.get(lay,'gnome'); sq=fam==OLD and id not in('webos','haiku')
        menu=dict(style=lau,bg='#F6'+pan[1:],fg=fg,panel='#22ffffff' if dark else '#14000000',radius=0 if sq else 12,**(dict(icon=78) if lau=='grid' else {}))
        add(id,name,fam,year,desc,wall=id,accent=ac if 40<lum(ac)<215 else mixc(ac,'#777777',.5),title=pan,titleOff=mixc(pan,bg,.6) if pan!=bg else mixc(pan,'#808080',.12),square=sq,transparent=not sq,cursor='black' if dark else 'light',icons=icons,
            mods=cap(id,**(LEFT if lay in('dock','right') else MID)),shell=shell(id,layout(lay,p,dark),pack,menu,ac,dark,font=font+', Segoe UI'),**(dict(dark=True) if dark else {}))
