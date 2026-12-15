import os, re, sys, json

SRC = os.environ.get('GUN6_PROJECT_JS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'patched', 'assets', 'src', 'project.js'))
p = open(SRC, encoding='utf-8').read()
orig = p
log = []

def must(old, count=1, name=''):
    n = p.count(old)
    if n != count:
        print(f'[FAIL] {name}: expected {count} got {n}')
        sys.exit(1)
    log.append(f'  ok  {name} x{count}')

# ---------- 1) 广告全部关掉（BuildAds 位于 title scene 的 Ads 槽位） ----------
old_buildads_video = 'isSupportVideoAd:function(){return!(!VIDEO_ID||""==VIDEO_ID)}'
p = p.replace(old_buildads_video,
              'isSupportVideoAd:function(){return!1}')
log.append(f'  ok  video ads off x{orig.count(old_buildads_video)}')

old_int = 'isSupportInterstitialAd:function(){return!(!Define.ENABLE_INTERSTITIAL_ADS||!INTERSTITIAL_ID||""===INTERSTITIAL_ID)}'
p = p.replace(old_int, 'isSupportInterstitialAd:function(){return!1}')
log.append(f'  ok  interstitial off x{orig.count(old_int)}')

old_ban = 'isSupportBannerAd:function(){return!(!BANNER_ID||""==BANNER_ID)}'
p = p.replace(old_ban, 'isSupportBannerAd:function(){return!1}')
log.append(f'  ok  banner off x{orig.count(old_ban)}')

old_rc = 'this.loadRemoveConfig()},loadRemoveConfig:function(){var e=this;PLAY68_SDK.remoteConfig('
p = p.replace(old_rc, 'this.loadRemoveConfig()},loadRemoveConfig:function(){var e=this;void 0&&(function(){})(')
log.append(f'  ok  remoteConfig no-op x{orig.count(old_rc)}')

# ---------- 2) Player.checkOpenGiveMarking 永远返回 false（不打分） ----------
old_give = 'checkOpenGiveMarking:function(){return!1}'
allgive = p.count(old_give)
p = p.replace(old_give, 'checkOpenGiveMarking:function(){return!1}')
log.append(f'  ok  giveMarking disabled x{allgive}')

# ---------- 3) 加入离线 SDK 桥接层 ----------
OFFLINE_JS = r'''
;(function(){
  if (typeof window === "undefined"){ return; }
  var OFF_ID_KEY = "of_open_id";
  var OFF_VER_KEY = "of_save_version";
  var OFF_DATA_KEY = "of_save_cache";
  function LS(){ try { return (typeof cc!=="undefined" && cc.sys && cc.sys.localStorage) ? cc.sys.localStorage : window.localStorage; } catch(e){ return null; } }
  function lsGet(k){ var s = LS(); try { return s ? s.getItem(k) : null; } catch(e){ return null; } }
  function lsSet(k,v){ var s = LS(); try { if (s) s.setItem(k, v); } catch(e){} }
  function b64enc(u8){
    var s="", i, c="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    for(i=0;i<u8.length;i+=3){
      var a=u8[i], b=u8[i+1], d=u8[i+2];
      s+=c[a>>2]+c[((a&3)<<4)|((b||0)>>4)]+(b===undefined?"=":c[((b&15)<<2)|((d||0)>>6)])+(d===undefined?"=":c[d&63]);
    }
    return s;
  }
  function b64dec(str){
    var c="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", out=[], i, buf=0, bits=0;
    str = String(str).replace(/[^A-Za-z0-9+/=]/g,'');
    for(i=0;i<str.length;i++){
      var ch=str.charAt(i);
      if(ch==='=') break;
      var v=c.indexOf(ch); if(v<0) continue;
      buf=(buf<<6)|v; bits+=6;
      if(bits>=8){ bits-=8; out.push((buf>>bits)&0xff); }
    }
    return out;
  }
  function uid(){
    var id = lsGet(OFF_ID_KEY);
    if(!id){ id = "offline-" + Date.now().toString(36) + Math.floor(Math.random()*1e6).toString(36); lsSet(OFF_ID_KEY, id); }
    return id;
  }
  function cb(fn, ok, data){ if (typeof fn === "function"){ try { fn(ok, data); } catch(e){} } }
  var off = {
    __offline: true,
    getPlayerInfo: function(){ return { id: uid(), name: "Player", photo: "", type: "guest" }; },
    getUserInfo: function(){ return JSON.stringify(this.getPlayerInfo()); },
    getUserSign: function(){ return ""; },
    getEntryPointData: function(){ return "{}"; },
    getContextInfo: function(){ return { id: null, type: "SOLO" }; },
    getDeviceId: function(){ return uid(); },
    getCountryCode: function(){ return "CN"; },
    getLocale: function(){ return "zh_CN"; },
    getFullLocale: function(){ return "zh_CN"; },
    getSafeTop: function(){ return 0; },
    getSafeBottom: function(){ return 0; },
    logEvent: function(){},
    setLoadingProgress: function(){},
    init: function(fn){ cb(fn, true, this.getPlayerInfo()); },
    initSdk: function(fn){ cb(fn, true, this.getPlayerInfo()); },
    start: function(fn){ cb(fn, true, this.getPlayerInfo()); },
    startGame: function(fn){ cb(fn, true, this.getPlayerInfo()); },
    startLogin: function(fn){ cb(fn, true, this.getPlayerInfo()); },
    getDataAsync: function(keys, fn){ var raw = lsGet(OFF_DATA_KEY); var o = null; try { o = raw ? JSON.parse(raw) : null; } catch(e){ o = null; } cb(fn, true, o || {}); },
    getData: function(keys, fn){ this.getDataAsync(keys, fn); },
    setDataAsync: function(data, fn){ try { lsSet(OFF_DATA_KEY, JSON.stringify(data)); } catch(e){} cb(fn, true, true); },
    setData: function(data, fn){ this.setDataAsync(data, fn); },
    onReady: function(fn){ cb(fn, true, { ok: true }); },
    remoteConfig: function(fn){ cb(fn, true, {}); },
    getRewardedVideoAsync: function(id, fn){ cb(fn, true, { id: id }); },
    getRewardedVideoAsyncV3: function(id, fn){ cb(fn, true, { id: id }); },
    showAsync: function(ad, fn){ cb(fn, true, true); },
    showAsyncV3: function(ad, fn){ cb(fn, true, true); },
    getInterstitialAdAsync: function(id, fn){ cb(fn, true, { id: id }); },
    getInterstitialAdAsyncV3: function(id, fn){ cb(fn, true, { id: id }); },
    getBannerAsync: function(id, fn){ cb(fn, true, { id: id }); },
    getBannerAsyncV3: function(id, fn){ cb(fn, true, { id: id }); },
    showBannerAsyncV3: function(){}, hideBannerAsyncV3: function(){}, closeBannerAsync: function(){}, closeBannerAsyncV3: function(){},
    purchaseAsync: function(pid, payload, fn){ cb(fn, false, { code: 6, message: "offline" }); },
    consumePurchaseAsync: function(token, fn){ cb(fn, false, { code: 6, message: "offline" }); },
    getPurchasesAsync: function(fn){ cb(fn, true, []); },
    getPurchasesHistoryAsync: function(fn){ cb(fn, true, []); },
    getPurchasesSubsAsync: function(fn){ cb(fn, true, []); },
    getPurchasesHistorySubsAsync: function(fn){ cb(fn, true, []); },
    getCatalogAsync: function(a, b){ var fn = (typeof b === "function") ? b : a; cb(fn, true, {}); },
    getCatalogSubsAsync: function(a, b){ var fn = (typeof b === "function") ? b : a; cb(fn, true, {}); },
    giveMarking: function(){},
    shareBase64: function(base64, text, fn){ cb(fn, false, { code: -1, message: "offline" }); },
    addNotification: function(){}, removeNotification: function(){},
    vibrate: function(){}, isSupportAd: function(){ return "false"; },
    setItem: function(k, v){ lsSet("of_" + k, v); },
    getItem: function(k){ return lsGet("of_" + k); },
    removeItem: function(k){ var s = LS(); try { if (s) s.removeItem("of_" + k); } catch(e){} },
    getDataVerCode: function(){ return parseInt(lsGet(OFF_VER_KEY) || "0", 10) || 0; },
    setDataVerCode: function(v){ lsSet(OFF_VER_KEY, String(v)); },
    webViewCallback: function(){}, SdkCallback: function(){},
    feedback: function(){}, support: function(){}, openUrl: function(){}, openMarket: function(){},
    clipboardText: function(){ return ""; }, setClipboardData: function(){}, getClipboardData: function(){ return ""; },
    createShortcutAsync: function(fn){ cb(fn, true, true); },
    alertDialog: function(){}, confirm: function(){}, confirmNew: function(){}, confirmQuit: function(){},
    initAdMobManager: function(){}, initBumbleManager: function(){}, setDebugMode: function(){}
  };
  function noopCallback(){}
  var SDK = {
    __offline: true,
    player: { id: "", photo: "", name: "" },
    playerLogin: true,
    ERROR: "error", LOADED: "loaded", OPENED: "opened", CLICKED: "clicked", CLOSED: "closed",
    DISPLAYED: "displayed", HIDDEN: "hidden", INTERSTITIAL: "interstitial",
    REWARDED_VIDEO: "rewarded_video", BANNER: "banner",
    SdkCallbackStore: {},
    exception: function(code, msg){ return { code: code, message: msg || "offline" }; }
  };
  for (var k in off){ if (off.hasOwnProperty(k)) { SDK[k] = off[k]; } }
  SDK.init = function(fn){ var pl = this.getPlayerInfo(); this.player = pl; this.playerLogin = true; cb(fn, true, pl); };
  SDK.initSdk = SDK.init;
  SDK.start = SDK.init;
  SDK.startGame = SDK.init;
  SDK.startLogin = SDK.init;
  SDK.getPlayerInfo = function(){ var pl = off.getPlayerInfo(); this.player = pl; return pl; };
  window.PLAY68_SDK = SDK;
  window.__OFFLINE_GUN6__ = { version: 2, ready: true };
  console.log("[offline] PLAY68_SDK replaced, uid=" + SDK.getPlayerInfo().id);
})();
'''

anchor = "window.__require=function e(r,n,t)"
if anchor not in p:
    print('[FAIL] anchor for offline js missing')
    sys.exit(1)
# 插到 project.js 最前面：保证 PLAY68_SDK 一定存在
p = OFFLINE_JS + '\n' + p
log.append('  ok  offline SDK bridge injected at top of project.js')

# 同时往 index.html 里也插一份（防止别处先用到）
IDX = os.environ.get('GUN6_INDEX_HTML', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'patched', 'assets', 'index.html'))
h = open(IDX, encoding='utf-8').read()
MARK = '<script src="src/settings.js" charset="utf-8"></script>'
if '__offline_sdk' not in h:
    h = h.replace(MARK, '<script src="src/offline_sdk.js"></script>\n  ' + MARK)
    open(IDX, 'w', encoding='utf-8').write(h)
    open(os.path.join(os.path.dirname(IDX), 'src', 'offline_sdk.js'), 'w', encoding='utf-8').write(OFFLINE_JS)
    log.append('  ok  index.html includes src/offline_sdk.js')

open(SRC, 'w', encoding='utf-8').write(p)
print('\n'.join(log))
print('done, delta =', len(p) - len(orig))
