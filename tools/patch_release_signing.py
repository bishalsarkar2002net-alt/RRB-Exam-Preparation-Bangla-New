from pathlib import Path

p = Path("app/build.gradle")
s = p.read_text(encoding="utf-8")
if "signingConfigs {" not in s:
    if "android {" not in s:
        raise SystemExit("Android Gradle block not found; cannot configure release signing safely.")
    s += r"""

// Persistent release signing: values are supplied only through GitHub Actions secrets.
android {
    signingConfigs {
        release {
            storeFile file(System.getenv("ANDROID_KEYSTORE_PATH"))
            storePassword System.getenv("ANDROID_STORE_PASSWORD")
            keyAlias System.getenv("ANDROID_KEY_ALIAS")
            keyPassword System.getenv("ANDROID_KEY_PASSWORD")
        }
    }
    buildTypes {
        release {
            signingConfig signingConfigs.release
            minifyEnabled false
            shrinkResources false
        }
    }
}
"""
    p.write_text(s, encoding="utf-8")
print("Persistent release signing configured from environment secrets.")
