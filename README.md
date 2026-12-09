# pagine-agent (copia per Roberta Pazzagli (Il Sentiero delle Voci))

Pubblica post programmati sulla pagina Facebook di Roberta Pazzagli (Il Sentiero delle Voci). Gira su GitHub Actions ogni 10 minuti.

## Come funziona

- Il registro (`reg2026.csv`) e i media (`Images`, `Video`, `Text`) stanno su Google Drive, in una cartella per pagina.
- Un post esce solo se nel registro la colonna `APPROVATO` vale `sì`, e l'orario `ORA` è passato.
- Lo stato di ogni post sta in `state/<TAG>.json`, committato dopo ogni ciclo: nessun post esce due volte.
- Se un post è in ritardo di più di 30 minuti rispetto all'orario, viene saltato.
- Se un post fallisce, si ritenta dopo 30 minuti, solo nello stesso giorno.

## Configurazione da completare

Prima del primo avvio vanno sostituiti i valori `DA_IMPOSTARE` in `config/pages.json`: ID della pagina e ID della cartella Drive. Per Instagram va aggiunto `"instagram_account_id"` (account IG collegato alla pagina); per Threads va aggiunto `"threads_user_id"`. La piattaforma di ogni post la decide la colonna `PIATTAFORME` del registro (`facebook`, `instagram`, `threads`, separati da virgola). Threads pubblica righe `Testo` (solo testo) e `Post` (testo + immagine), massimo 500 caratteri; il primo commento diventa una risposta. Il portale mostra lo stato dei post Facebook.

Il ciclo automatico ogni 10 minuti è spento finché la configurazione non è completa: si accende togliendo il commento a `schedule` in `.github/workflows/publish.yml`.

Segreti (Settings → Secrets and variables → Actions):
- `FB_TOKEN_SDV`: token di Pagina
- `GDRIVE_SA_JSON`: chiave JSON del service account Google
- `THREADS_TOKEN_SDV`: token utente Threads (facoltativo, solo se si pubblica su Threads)
- `GH_SECRETS_TOKEN`: token GitHub fine-grained con «Secrets: read and write» su questo repo, usato dal workflow `threads-token` per rinnovare ogni lunedì il token Threads (che scade dopo 60 giorni)
- `NTFY_TOPIC`: canale ntfy per gli avvisi sul telefono di Roberta (app ntfy, iscriversi allo stesso nome)
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`: avvisi (opzionali)

## Prove in locale

```
pip install -r requirements.txt pytest
python -m pytest -q
python -m pagine_agent --local-root <cartella> --only SdV --dry-run --now 2026-11-26T19:30:00+01:00
```

`<cartella>` deve contenere una sottocartella `SdV/` con `reg2026.csv`, `Images/`, `Video/`, `Text/`. Le prove con `--dry-run` non pubblicano e non scrivono lo stato.
