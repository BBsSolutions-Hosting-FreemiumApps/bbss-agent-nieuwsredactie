# AGENTS.md — bbss-agent-nieuwsredactie

## Project
Managed agent (Mistral Agents SDK 1.1.3) die AI-nieuws redigeert en publiceert in
de collectie ai_nieuws op auto.bbss.to via de EmDash REST API. Publiceren gebeurt
alleen na expliciete goedkeuring van Ben (permission rule decision="ask" op
publiceer_artikel).

## Vaste regels voor elke AI-assistent op deze repository
1. Audit eerst: bij elke wijzigingsopdracht eerst een ronde die alleen
   rapporteert. Fixes pas na expliciete goedkeuring van Ben.
2. Nooit twee AI-tools tegelijk op dezelfde repository.
3. Antwoorden in het Nederlands; code, identifiers en termen mogen Engels zijn.
4. Geen nieuwe dependencies zonder overleg met Ben.
5. Secrets (EMDASH_TOKEN) staan in de Mistral Studio Secret Manager en komen
   nooit in deze repository.
6. De redactieregels zijn leidend: feitelijke tekst, bronvermelding, geen
   speculatie als feit; de INSTRUCTIES in `main.py` gelden.
7. Wire-formaat van EmDash (PT-blokken, create-body, 409-gedrag) alleen wijzigen
   na verificatie tegen de draaiende EmDash-versie.
