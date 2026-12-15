import os, re, sys

BASE = os.environ.get('GUN6_ASSETS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'patched', 'assets'))
SDK = BASE + '/sdk.app.min.js'
s = open(SDK, encoding='utf-8').read()
log = []

if '__OFFLINE_SDK__' in s:
    print('[SKIP] sdk.app.min.js already patched')
    sys.exit(0)

# 1) 玩家信息：不依赖原生 getPlayerInfo
old_getplayer = 'getPlayerInfo:function(){if(this.player.id===""){var e=h("getUserInfo");var t=null;try{t=JSON.parse(e)}catch(e){t=null}t&&(this.player=t)}return this.player}'
new_getplayer = ('getPlayerInfo:function(){if(this.player.id===""||!this.player.id){'
                 'var t={id:this.__offlineUid(),name:"Player",photo:"",type:"guest"};'
                 'try{var e=h("getUserInfo");var r=null;try{r=JSON.parse(e)}catch(x){r=null};'
                 'if(r&&r.id){t=r}}catch(x){}this.player=t;this.playerLogin=!0}return this.player}')

# 2) init：直接成功
old_init = 'init:function(e){this.getPlayerInfo();if(!this.playerLogin){this.startLogin(e);return}I(e,true,this.player)}'
new_init = 'init:function(e){var t=this.getPlayerInfo();this.playerLogin=!0;this.__offlineHideWebView();I(e,true,t||this.player)}'

# 3) startLogin / login 回调：直接成功并回调游戏
old_startlogin = 'startLogin:function(e){var t=this;var a="startLogin";this.addCallback(a,function(a){if(a.code===0){t.playerLogin=true;if(a.data&&a.data.photo===""){a.data.photo=t.defaultPhoto}t.player=a.data;I(e,true,t.player)}else{I(e,false,new v("login error",a.code))}});u(a,a)}'
new_startlogin = ('startLogin:function(e){var t=this;var pl=t.getPlayerInfo();t.playerLogin=!0;'
                  'try{var cb=t.SdkCallback;if(typeof cb==="function"){cb.call(t,"startLogin",JSON.stringify({code:0,data:pl}))}}catch(x){}'
                  'I(e,true,pl)}')

patches = [
    (old_getplayer, new_getplayer, 'getPlayerInfo local'),
    (old_init, new_init, 'init no login page'),
    (old_startlogin, new_startlogin, 'startLogin auto-success'),
]
for old, new, name in patches:
    c = s.count(old)
    if c != 1:
        print(f'[FAIL] {name}: expected 1, got {c}')
        sys.exit(1)
    s = s.replace(old, new)
    log.append(f'  ok  {name}')

# 4) 加离线工具方法
# 放到 prototype 整体赋值之后，否则会被覆盖
proto_end = s.find('};var _=new P;')
if proto_end < 0:
    print('[FAIL] cannot find end of P.prototype')
    sys.exit(1)
anchor = '};var _=new P;'
if s.count(anchor) != 1:
    print('[FAIL] anchor not unique')
    sys.exit(1)
helpers = (
    'P.prototype.__offlineUid=function(){try{var st=(typeof cc!=="undefined"&&cc.sys&&cc.sys.localStorage)?cc.sys.localStorage:window.localStorage;'
    'var id=st?st.getItem("of_open_id"):null;if(!id){id="offline-"+Date.now().toString(36)+Math.floor(Math.random()*1e6).toString(36);st&&st.setItem("of_open_id",id)}return id}catch(e){return "offline-player"}};'
    'P.prototype.__offlineHideWebView=function(){try{if(window.PLAY68_APP&&window.PLAY68_APP.hideWebView)window.PLAY68_APP.hideWebView()}catch(e){}};'
    'window.__OFFLINE_SDK__=true;'
)
s = s.replace(anchor, '};' + helpers + 'var _=new P;')
log.append('  ok  offline helpers added')

open(SDK, 'w', encoding='utf-8').write(s)
print('\n'.join(log))
print('OK')
