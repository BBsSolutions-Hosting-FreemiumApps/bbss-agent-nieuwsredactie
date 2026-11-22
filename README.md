# bbss-agent-nieuwsredactie

Managed agent van BBs Solutions, gebouwd met de Mistral Agents SDK (versie 1.1.3).
De agent redigeert AI-nieuws en publiceert artikelen op auto.bbss.to via de EmDash
REST API (collectie `ai_nieuws`). Publiceren vereist expliciete goedkeuring van Ben.

## Wat de agent doet
- Beoordeelt aangeleverde nieuwsitems en slaat dubbele of reeds behandelde items over.
- Schrijft per item een kort Nederlands artikel (150 tot 250 woorden) met een
  samenvatting van twee tot drie zinnen, een leesbare slug en bronvermelding.
- Maakt het item aan via `POST /_emdash/api/content/ai_nieuws` en publiceert het via
  `POST /_emdash/api/content/ai_nieuws/{id}/publish`.
- Een HTTP 409 betekent dat het slug al bestaat; de agent meldt dit als
  `slug_bestaat_al` en stelt een nieuw slug voor.

## Bestanden
- `main.py` — definitie van de agent, de instructies en de publicatietool
- `pyproject.toml` — projectnaam en dependencies
- `.env.example` — voorbeeldomgeving voor lokaal gebruik
- `AGENTS.md` — vaste werkwijze voor AI-assistenten op deze repository

## Benodigdheden
- Python 3.12 of nieuwer
- uv (https://docs.astral.sh/uv/)
- Een MISTRAL_API_KEY met workflows ingeschakeld (Mistral Studio)
- De GitHub-connector gekoppeld in Mistral Studio (nodig voor de deploy)
- Een EmDash API-token met de scopes `content:create` en `content:publish`

## Secrets (Mistral Studio Secret Manager)
| Naam | Doel |
| --- | --- |
| EMDASH_TOKEN | Schrijven en publiceren in EmDash op auto.bbss.to |

De omgevingsvariabele `EMDASH_BASE_URL` (standaard `https://auto.bbss.to`) kan
desgewenst worden aangepast, bijvoorbeeld voor een testomgeving.

## Installeren en deployen
```bash
uv sync
cp .env.example .env   # vul MISTRAL_API_KEY in
uv run --env-file .env agents deploy
```

Na een geslaagde deploy is de agent zichtbaar en bruikbaar in Vibe onder Agents.

## Nog verifiëren bij de eerste proefronde
- Het exacte publicatiepad (`/_emdash/api/content/ai_nieuws/{id}/publish`) en de
  veldnamen (`tekst` naast `samenvatting`) checken tegen de EmDash-versie die op
  auto.bbss.to draait.
