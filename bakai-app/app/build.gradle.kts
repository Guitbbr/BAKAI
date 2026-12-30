plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "br.bakai.app"
    compileSdk = 34

    defaultConfig {
        applicationId = "br.bakai.app"
        minSdk = 26
        targetSdk = 34
        // Obtainium compara versionCode: sempre aumente a cada release.
        versionCode = 1
        versionName = "0.1.0"
    }

    // Assinatura de release: a chave NUNCA fica no repositorio.
    // O GitHub Actions injeta via secrets (veja docs/ASSINATURA.md).
    // Sem secrets, o build release sai sem assinatura e o workflow
    // publica o APK debug como reserva (com aviso no log).
    val keystorePath = System.getenv("BAKAI_KEYSTORE_PATH")
    signingConfigs {
        if (!keystorePath.isNullOrBlank()) {
            create("release") {
                storeFile = file(keystorePath)
                storePassword = System.getenv("BAKAI_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("BAKAI_KEY_ALIAS")
                keyPassword = System.getenv("BAKAI_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            if (!keystorePath.isNullOrBlank()) {
                signingConfig = signingConfigs.getByName("release")
            }
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

// Sem dependencias externas de proposito: UI programatica + APIs do Android.
// Isso mantem o build rapido, leve e robusto no GitHub Actions (custo R$ 0).
dependencies {
}
