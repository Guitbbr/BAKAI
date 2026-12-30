# Assinatura do APK (a "identidade" do app)

O Android só atualiza um app se a nova versão tiver a **mesma assinatura**
da anterior. O Obtainium depende disso. Por isso a chave de assinatura
é preciosa — e **nunca fica dentro do repositório**.

## Como gerar (uma única vez, num computador com Java)

```
keytool -genkeypair -v -keystore bakai-release.jks -alias bakai \
  -keyalg RSA -keysize 2048 -validity 10000
```

Guarde o arquivo `bakai-release.jks` e as senhas em lugar seguro
(pendrive de backup + gerenciador de senhas). Perder a chave =
não conseguir mais atualizar o app instalado; teria que desinstalar
e instalar do zero.

## Como ligar no GitHub (sem expor a chave)

No repositório `Guitbbr/BAKAI` → Settings → Secrets and variables →
Actions, criar:

| Secret | Valor |
|---|---|
| `BAKAI_KEYSTORE_BASE64` | conteúdo do `.jks` em base64 |
| `BAKAI_KEYSTORE_PASSWORD` | senha do keystore |
| `BAKAI_KEY_ALIAS` | `bakai` |
| `BAKAI_KEY_PASSWORD` | senha da chave |

O workflow `.github/workflows/build-apk.yml` já sabe usar esses secrets.
Sem eles, ele publica o APK debug (funciona, mas cada build de debug
pode ter assinatura diferente — por isso o certo é configurar a chave
antes da primeira instalação definitiva).
