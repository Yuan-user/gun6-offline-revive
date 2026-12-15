// ===== 音频修复 =====
// WebView 里的音频如果没有进入 running 状态，Android 就不会把音量键绑到这个 App 的媒体流，
// 表现就是「调音量时识别不到 App 有声音」。这里在首次触摸时把 AudioContext 拉起来，
// 并保证 cc.audioEngine 的音量不是 0。
(function () {
  if (typeof window === 'undefined') { return; }
  var AC = window.AudioContext || window.webkitAudioContext;
  var ctx = null;

  function ensureContext() {
    try {
      if (!AC) { return null; }
      if (!ctx) {
        ctx = AC.__offlineCtx || (AC.__offlineCtx = new AC());
      }
      if (ctx.state === 'suspended') { ctx.resume(); }
      return ctx;
    } catch (e) { return null; }
  }

  function ensureVolumes() {
    try {
      if (typeof cc !== 'undefined' && cc.audioEngine) {
        if (cc.audioEngine.getMusicVolume && cc.audioEngine.getMusicVolume() === 0) {
          cc.audioEngine.setMusicVolume(1);
        }
        if (cc.audioEngine.getEffectsVolume && cc.audioEngine.getEffectsVolume() === 0) {
          cc.audioEngine.setEffectsVolume(1);
        }
      }
    } catch (e) {}
  }

  function unlock() {
    ensureContext();
    ensureVolumes();
  }

  // 首次触摸/点击时解锁（Android WebView 的自动播放策略）
  ['touchstart', 'touchend', 'mousedown', 'pointerdown'].forEach(function (ev) {
    document.addEventListener(ev, unlock, { capture: true, passive: true });
  });

  // 每次有音频播放时也顺手检查一下 context 状态
  if (AC && AC.prototype) {
    var origCreate = AC.prototype.createBufferSource;
    if (origCreate && !origCreate.__offlineHooked) {
      AC.prototype.createBufferSource = function () {
        if (this.state === 'suspended') { try { this.resume(); } catch (e) {} }
        return origCreate.apply(this, arguments);
      };
      AC.prototype.createBufferSource.__offlineHooked = true;
    }
  }

  window.__OFFLINE_AUDIO__ = true;
})();
