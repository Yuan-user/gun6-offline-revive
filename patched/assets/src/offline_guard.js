// ===== 离线补丁：把 PLAY68 SDK 的网络/广告/存档调用全部本地化 =====
// 目标：原生壳里的 WebView 登录页、广告平台、云端存档都用不上时，游戏照样能跑
(function () {
  if (typeof window === 'undefined' || !window.PLAY68_SDK) { return; }
  var S = window.PLAY68_SDK;

  var ID_KEY = 'of_open_id';
  var VER_KEY = 'of_save_version';
  var DATA_KEY = 'of_save_cache';

  function store() {
    try {
      if (typeof cc !== 'undefined' && cc.sys && cc.sys.localStorage) { return cc.sys.localStorage; }
      return window.localStorage;
    } catch (e) { return null; }
  }
  function get(k) { var s = store(); try { return s ? s.getItem(k) : null; } catch (e) { return null; } }
  function set(k, v) { var s = store(); try { if (s) { s.setItem(k, v); } } catch (e) {} }
  function uid() {
    var id = get(ID_KEY);
    if (!id) {
      id = 'offline-' + Date.now().toString(36) + Math.floor(Math.random() * 1e6).toString(36);
      set(ID_KEY, id);
    }
    return id;
  }
  function call(fn, ok, data) {
    if (typeof fn === 'function') { try { fn(ok, data); } catch (e) {} }
  }

  // 1) 玩家信息 / 登录：不再请求任何服务端
  S.getPlayerInfo = function () {
    var pl = { id: uid(), name: 'Player', photo: '', type: 'guest' };
    this.player = pl;
    this.playerLogin = true;
    return pl;
  };
  S.getUserInfo = function () { return JSON.stringify(this.getPlayerInfo()); };
  S.getUserSign = function () { return ''; };
  S.getDeviceId = function () { return uid(); };
  S.getEntryPointData = function () { return '{}'; };

  // 2) 生命周期：init 直接成功，绝不拉起登录页
  S.init = function (fn) {
    var pl = this.getPlayerInfo();
    call(fn, true, pl);
  };
  S.initSdk = S.init;
  S.start = S.init;
  S.startGame = S.init;
  S.startLogin = S.init;
  S.onReady = function (fn) { call(fn, true, { ok: true }); };

  // 3) 存档走本地
  S.getDataAsync = function (keys, fn) {
    var raw = get(DATA_KEY), o = null;
    try { o = raw ? JSON.parse(raw) : null; } catch (e) { o = null; }
    call(fn, true, o || {});
  };
  S.getData = function (keys, fn) { this.getDataAsync(keys, fn); };
  S.setDataAsync = function (data, fn) { try { set(DATA_KEY, JSON.stringify(data)); } catch (e) {} call(fn, true, true); };
  S.setData = function (data, fn) { this.setDataAsync(data, fn); };
  S.getDataVerCode = function () { return parseInt(get(VER_KEY) || '0', 10) || 0; };
  S.setDataVerCode = function (v) { set(VER_KEY, String(v)); };

  // 4) 广告：全部不加载，回调直接给成功，避免卡住流程
  S.remoteConfig = function (fn) { call(fn, true, {}); };
  S.getRewardedVideoAsync = function (id, fn) { call(fn, true, { id: id }); };
  S.getRewardedVideoAsyncV3 = function (id, fn) { call(fn, true, { id: id }); };
  S.getInterstitialAdAsync = function (id, fn) { call(fn, true, { id: id }); };
  S.getInterstitialAdAsyncV3 = function (id, fn) { call(fn, true, { id: id }); };
  S.getBannerAsync = function (id, fn) { call(fn, true, { id: id }); };
  S.getBannerAsyncV3 = function (id, fn) { call(fn, true, { id: id }); };
  S.showAsync = function (ad, fn) { call(fn, true, true); };
  S.showAsyncV3 = function (ad, fn) { call(fn, true, true); };
  S.showBannerAsyncV3 = function () {};
  S.hideBannerAsyncV3 = function () {};
  S.closeBannerAsync = function () {};
  S.closeBannerAsyncV3 = function () {};
  S.isSupportAd = function () { return 'false'; };

  // 5) 内购：给失败回调，不会无限转圈
  S.purchaseAsync = function (pid, payload, fn) { call(fn, false, { code: 6, message: 'offline' }); };
  S.consumePurchaseAsync = function (token, fn) { call(fn, false, { code: 6, message: 'offline' }); };
  S.getPurchasesAsync = function (fn) { call(fn, true, []); };
  S.getPurchasesHistoryAsync = function (fn) { call(fn, true, []); };
  S.getCatalogAsync = function (a, b) { call((typeof b === 'function' ? b : a), true, {}); };

  // 6) 杂项
  S.logEvent = function () {};
  S.giveMarking = function () {};
  S.shareBase64 = function (b64, text, fn) { call(fn, false, { code: -1, message: 'offline' }); };
  S.addNotification = function () {};
  S.removeNotification = function () {};
  S.vibrate = function () {};
  S.setItem = function (k, v) { set('of_' + k, v); };
  S.getItem = function (k) { return get('of_' + k); };
  S.removeItem = function (k) { var s = store(); try { if (s) { s.removeItem('of_' + k); } } catch (e) {} };
  S.webViewCallback = function () {};

  window.__OFFLINE_PATCH__ = 3;
  try { console.log('[offline] patch v3 applied, uid=' + uid()); } catch (e) {}
})();
