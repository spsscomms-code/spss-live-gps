#!/usr/bin/env python3
from pathlib import Path
import re

manifest_path = Path("android/app/src/main/AndroidManifest.xml")
if not manifest_path.exists():
    raise SystemExit("AndroidManifest.xml tidak dijumpai")

manifest = manifest_path.read_text(encoding="utf-8")
permissions = [
    "android.permission.RECORD_AUDIO",
    "android.permission.MODIFY_AUDIO_SETTINGS",
]
for permission in permissions:
    tag = f'<uses-permission android:name="{permission}" />'
    if permission not in manifest:
        manifest = manifest.replace("<application", f"    {tag}\\n\\n    <application", 1)
manifest_path.write_text(manifest, encoding="utf-8")

main_path = Path("android/app/src/main/java/com/spss/livegpspatrol/MainActivity.java")
main_path.parent.mkdir(parents=True, exist_ok=True)
package_name = "com.spss.livegpspatrol"
main_java = """package com.spss.livegpspatrol;

import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    private boolean immersiveMode = false;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (getBridge() != null && getBridge().getWebView() != null) {
            getBridge().getWebView().addJavascriptInterface(new AndroidControls(), "Android");
        }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus && immersiveMode) {
            applyImmersiveMode(true);
        }
    }

    private void applyImmersiveMode(boolean enabled) {
        immersiveMode = enabled;
        final View decor = getWindow().getDecorView();
        if (enabled) {
            decor.setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_FULLSCREEN
            );
        } else {
            decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        }
    }

    private class AndroidControls {
        @JavascriptInterface
        public void setImmersiveMode(final boolean enabled) {
            runOnUiThread(() -> applyImmersiveMode(enabled));
        }

        @JavascriptInterface
        public boolean isImmersiveMode() {
            return immersiveMode;
        }

        @JavascriptInterface
        public void setKeepScreenOn(final boolean enabled) {
            runOnUiThread(() -> {
                if (enabled) {
                    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                } else {
                    getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                }
            });
        }
    }
}
"""
main_path.write_text(main_java, encoding="utf-8")
print("Android permissions and native screen controls configured.")
