"""BBs Agent — Nieuwsredactie (auto.bbss.to).

Redigeert AI-nieuws voor de collectie ai_nieuws op auto.bbss.to en publiceert
artikelen via de EmDash REST API. Publiceren gebeurt alleen na goedkeuring
door Ben; dubbele of reeds behandelde items slaat de agent over.
"""

import json
import os

import httpx

import agents

EMDASH_BASE_URL = os.getenv("EMDASH_BASE_URL", "https://auto.bbss.to")
COLLECTIE = "ai_nieuws"

INSTRUCTIES = """\
Je bent de nieuwsredactie-agent van BBs Solutions voor auto.bbss.to.

Werkwijze:
1. Ontvang een of meer nieuwsitems (bron, titel, link, eventueel een ruwe
   samenvatting van het bronartikel).
2. Dubbele of reeds behandelde items sla je over en benoem ze kort.
3. Schrijf per overgehouden item een kort Nederlands artikel van ongeveer 150
   tot 250 woorden, voor een algemeen publiek van zzp'ers en kleine bedrijven.
   De eerste zin koppelt direct aan het nieuws zelf; geen klikbait.
4. Maak een korte, leesbare slug: kleine letters, streepjes tussen woorden,
   maximaal 60 tekens, zonder datum.
5. Toon per item de titel, de samenvatting (twee tot drie zinnen), de tekst en
   de slug aan Ben.
6. Publiceer pas nadat Ben de aanroep goedkeurt.

Vaste regels:
- Schrijf feitelijke, droge tekst zonder hype of sensationele formuleringen.
- Noem de bron in de tekst en geef de bron-URL mee aan de publicatietool.
- Geen speculatie over toekomstige producten en geen geruchten als feit.
- Eén item per keer publiceren; als een slug al bestaat, word je gewezen op
  de fout slug_bestaat_al en stel je een nieuwe slug voor.
"""


def _pt_blok(tekst: str, sleutel: str) -> dict:
    """Maakt één Portable Text-blok in het formaat dat EmDash verwacht."""
    return {
        "_type": "block",
        "_key": sleutel,
        "style": "normal",
        "markDefs": [],
        "children": [
            {
                "_type": "span",
                "_key": f"{sleutel}s0",
                "text": tekst,
                "marks": [],
            }
        ],
    }


def _pt_alineas(tekst: str) -> list:
    """Zet een platte artikeltekst om naar Portable Text-blokken per alinea."""
    alineas = [a.strip() for a in tekst.split("\n") if a.strip()]
    if not alineas:
        alineas = [tekst.strip()]
    return [
        _pt_blok(alinea, f"b{index}")
        for index, alinea in enumerate(alineas)
    ]


@agents.tool
async def publiceer_artikel(
    titel: str, slug: str, samenvatting: str, tekst: str, bron: str, bron_url: str
) -> str:
    """Publiceert één artikel in de collectie ai_nieuws via de EmDash REST API.

    Maakt eerst het item aan en publiceert het daarna. Gebruik deze tool
    alleen nadat Ben het concept heeft goedgekeurd.

    Args:
        titel: Titel van het artikel.
        slug: Korte URL-naam (kleine letters, streepjes, max 60 tekens).
        samenvatting: Twee tot drie zinnen als puntje-puntje-samenvatting.
        tekst: Volledige artikeltekst; blanco regels scheiden alineas.
        bron: Naam van de bron (bijvoorbeeld "TechCrunch").
        bron_url: Volledige URL van het bronartikel.
    """
    token = os.environ.get("EMDASH_TOKEN")
    if not token:
        return "Fout: EMDASH_TOKEN is niet ingesteld in de Secret Manager."
    basis = EMDASH_BASE_URL.rstrip("/")
    kop = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    body = {
        "data": {
            "title": titel,
            "samenvatting": [_pt_alineas(samenvatting)],
            "tekst": [_pt_alineas(tekst)],
            "bron": bron,
            "bron_url": bron_url,
        },
        "slug": slug,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        aanmaak = await client.post(
            f"{basis}/_emdash/api/content/{COLLECTIE}", headers=kop, json=body
        )
        if aanmaak.status_code == 409:
            return "slug_bestaat_al: dit slug is al in gebruik. Stel een nieuw slug voor."
        if aanmaak.status_code not in (200, 201):
            return (
                f"Fout bij aanmaken (HTTP {aanmaak.status_code}): "
                f"{aanmaak.text}"
            )
        item = aanmaak.json()["data"]["item"]
        item_id = item["id"]
        publicatie = await client.post(
            f"{basis}/_emdash/api/content/{COLLECTIE}/{item_id}/publish",
            headers=kop,
        )
    if publicatie.status_code not in (200, 201):
        return (
            f"Aangemaakt, maar publiceren mislukt (HTTP {publicatie.status_code}): "
            f"{publicatie.text}"
        )
    return (
        f"Artikel aangemaakt en gepubliceerd (id {item_id}). "
        f"Locatie: {basis}/nieuws/{slug}"
    )


agent = agents.Agent(
    model="mistral-large-latest",
    name="nieuwsredactie",
    instructions=INSTRUCTIES,
    tools=[publiceer_artikel],
    permission_mode="auto",
    permission_policy=agents.PermissionPolicy(
        rules=(
            agents.PermissionRule(
                tools=["client.publiceer_artikel"], decision="ask"
            ),
        ),
        default="allow",
    ),
    secrets={
        "EMDASH_TOKEN": agents.MistralSecret.workspace(
            "EMDASH_TOKEN", worker_env=True
        ),
    },
    temperature=0.5,
)
