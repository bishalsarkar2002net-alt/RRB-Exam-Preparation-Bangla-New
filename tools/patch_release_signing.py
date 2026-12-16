from pathlib import Path

p = Path("app/build.gradle")
source = p.read_text(encoding="utf-8")
marker = "// RRB_PERSISTENT_RELEASE_SIGNING"
if marker not in source:
    if "android {" not in source:
        raise SystemExit("Android Gradle block not found; cannot configure release signing safely.")
    source += r"""

// RRB_PERSISTENT_RELEASE_SIGNING
// Private signing material is supplied only through GitHub Actions secrets.
android {
    signingConfigs {
        rrbRelease {
            storeFile file(System.getenv("ANDROID_KEYSTORE_PATH"))
            storePassword System.getenv("ANDROID_STORE_PASSWORD")
            keyAlias System.getenv("ANDROID_KEY_ALIAS")
            keyPassword System.getenv("ANDROID_KEY_PASSWORD")
        }
    }
    buildTypes {
        release {
            signingConfig signingConfigs.rrbRelease
            minifyEnabled false
            shrinkResources false
        }
    }
}
"""
    p.write_text(source, encoding="utf-8")
print("Persistent release signing configured from environment secrets.")
