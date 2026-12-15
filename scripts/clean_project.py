import os, re, sys

SRC = os.environ.get('GUN6_PROJECT_JS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'patched', 'assets', 'src', 'project.js'))
p = open(SRC, encoding='utf-8').read()
orig = p

# 1) 先把上一版的离线桥接块拿掉（它原本插在文件最前面）
MARK_END = 'console.log("[offline] PLAY68_SDK replaced, uid=" + SDK.getPlayerInfo().id);\n})();\n'
if p.startswith('\n;(function(){'):
    idx = p.find(MARK_END)
    if idx < 0:
        print('[FAIL] cannot find end of previous offline block'); sys.exit(1)
    p = p[idx + len(MARK_END):]
    print('  ok  removed previous offline bridge')
else:
    print('[WARN] previous bridge not at head')

# 2) 还原 index.html 的注入已单独处理；这里只保证 project.js 干净

# 3) 关广告：把 BuildAds 的 isSupportVideoAd 改成返回 !1（上版已改，保持）
for old, new, name in [
    ('isSupportVideoAd:function(){return!(!VIDEO_ID||""==VIDEO_ID)}', 'isSupportVideoAd:function(){return!1}', 'video ads off'),
    ('isSupportInterstitialAd:function(){return!(!Define.ENABLE_INTERSTITIAL_ADS||!INTERSTITIAL_ID||""===INTERSTITIAL_ID)}', 'isSupportInterstitialAd:function(){return!1}', 'interstitial off'),
    ('isSupportBannerAd:function(){return!(!BANNER_ID||""==BANNER_ID)}', 'isSupportBannerAd:function(){return!1}', 'banner off'),
]:
    n = p.count(old)
    p = p.replace(old, new)
    print(f'  ok  {name} (matched {n})')

open(SRC, 'w', encoding='utf-8').write(p)
print('project.js head now:', repr(p[:60]))
print('delta from orig:', len(p) - len(orig))
