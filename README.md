# AppVisualFactures

Aplicació Streamlit per a la gestió i visualització de factures amb integració d'intel·ligència artificial (Ollama) i Google Drive.

## Funcionalitats
- **Login amb compte de Google**: autenticació OAuth2 per accedir al Drive de l'usuari.
- **Emmagatzematge al Drive**: les dades s'emmagatzemen a `Daily_App/Registro_usuario.csv` dins el Drive de l'usuari.
- **Gestió de factures**: puja i processa factures en format PDF, TXT o imatge. Les dades s'extreuen amb IA (Ollama) i s'afegeixen al registre.
- **Visualització avançada**: dashboard amb filtres, gràfics, mapa d'ubicacions i edició directa de dades.
- **Edició i exportació**: edita les dades directament des de la web i desa-les al Drive.

## Estructura al Google Drive
```
Daily_App/
├── Factures_Tractades/         # Directori per a factures tractades
└── Registro_usuario.csv        # Registre de factures de l'usuari
```

## Instal·lació
1. **Clona el repositori**
2. **Instal·la els requeriments**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configura credencials Google Drive**
   - Ves a [Google Cloud Console](https://console.cloud.google.com/)
   - Crea un projecte i habilita l'API de Google Drive
   - Descarrega el fitxer `credentials.json` (OAuth Client ID) i col·loca'l a la carpeta del projecte
   - També pots pujar-lo des de la web (sidebar)

## Ús
1. **Executa l'aplicació**
   ```bash
   streamlit run daily-data-app/src/main.py
   ```
2. **Autentica't amb Google**
   - Puja el fitxer `credentials.json` si no existeix
   - Prem "Autentica amb Google" i segueix el procés d'autorització
   - Les dades s'emmagatzemaran automàticament al teu Drive
3. **Puja i processa factures**
   - Accepta fitxers `.pdf`, `.txt`, `.png`, `.jpg`, `.jpeg`
   - Les dades s'extreuen amb IA i s'afegeixen al registre
4. **Visualitza i edita dades**
   - Dashboard amb filtres, gràfics, mapa i editor de dades

## Requeriments
Consulta el fitxer `requirements.txt` per a totes les dependències necessàries.

## Notes addicionals
- Per a la funcionalitat d'IA (Ollama), cal tenir el model local instal·lat i configurat.
- Per a l'extracció intel·ligent de factures, pots requerir un token de HuggingFace (consulta README_LLM_HF.txt).
- Si no s'autentica amb Google, l'app utilitza un fitxer local com a fallback.

## Suport
Per qualsevol dubte o problema, obre una issue al repositori o contacta amb l'autor.
