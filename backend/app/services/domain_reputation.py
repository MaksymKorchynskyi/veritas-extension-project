"""LOCAL_DOMAINS_REPUTATION: a curated reputation table of well-known news domains.

Cross-verification consults this table first, so a known domain gets its trust_index
instantly, without querying a search engine. Trust values use the same 0.0-1.0 scale as
the reputation agent (`REPUTATION_AGENT_PROMPT` in `app.services.cross_verification`).
"""

from typing import TypedDict


class DomainRecord(TypedDict):
    """Reputation entry of a single domain.

    Attributes:
        trust_index: Trust in [0, 1], used as the BRS base rate for credibility.
        summary: Short description of the outlet, in Ukrainian.
    """

    trust_index: float
    summary: str


LOCAL_DOMAINS_REPUTATION: dict[str, DomainRecord] = {
    # Ukrainian media.
    "pravda.com.ua": {
        "trust_index": 0.9,
        "summary": "Надійне українське видання (Українська правда). Одне з найвпливовіших онлайн-медіа в Україні.",
    },
    "suspilne.media": {
        "trust_index": 0.95,
        "summary": "Суспільне мовлення України. Високий стандарт журналістики, незалежне фінансування.",
    },
    "ukrinform.ua": {
        "trust_index": 0.9,
        "summary": "Національне інформаційне агентство України (Укрінформ). Висока достовірність офіційних даних.",
    },
    "liga.net": {
        "trust_index": 0.9,
        "summary": "Одне з найякісніших ділових та суспільно-політичних видань України (LB.ua/Liga).",
    },
    "nv.ua": {
        "trust_index": 0.85,
        "summary": "Надійне українське видання (НВ / New Voice). Якісна аналітика та журналістика.",
    },
    "tsn.ua": {
        "trust_index": 0.7,
        "summary": "Популярне українське медіа (ТСН / 1+1). Інколи використовує клікбейт, але загалом надійне.",
    },
    "unian.ua": {
        "trust_index": 0.6,
        "summary": "Українське інформаційне агентство (УНІАН). Часто публікує емоційні заголовки та клікбейт.",
    },
    "zn.ua": {
        "trust_index": 0.9,
        "summary": "Тижневик 'Дзеркало тижня'. Високоякісне аналітичне видання з великою репутацією.",
    },
    "hromadske.ua": {
        "trust_index": 0.85,
        "summary": "Громадське телебачення. Незалежне медіа з якісною журналістикою.",
    },
    "detector.media": {
        "trust_index": 0.9,
        "summary": "Медіа-критика та аналітика. Високий стандарт перевірки інформації.",
    },
    "interfax.com.ua": {
        "trust_index": 0.8,
        "summary": "Українське відділення міжнародного агентства Інтерфакс. Надійне джерело новин.",
    },
    "focus.ua": {
        "trust_index": 0.7,
        "summary": "Український тижневик Фокус. Помірно надійне видання.",
    },
    "censor.net": {
        "trust_index": 0.55,
        "summary": "Цензор.НЕТ — патріотично орієнтоване видання. Може мати емоційний ухил у подачі новин.",
    },
    "truha.ua": {
        "trust_index": 0.2,
        "summary": "Telegram-канал/агрегатор з низькою репутацією (Труха). Часто публікує неперевірені дані.",
    },
    "espreso.tv": {
        "trust_index": 0.7,
        "summary": "Український телеканал Еспресо. Надійне інформаційне джерело з деяким редакційним ухилом.",
    },
    "24tv.ua": {
        "trust_index": 0.65,
        "summary": "Канал 24. Популярне медіа, інколи використовує сенсаційні заголовки.",
    },
    "epravda.com.ua": {
        "trust_index": 0.85,
        "summary": "Економічна правда. Якісне ділове видання, частина медіагрупи Української правди.",
    },
    # International news agencies and English-language media.
    "reuters.com": {
        "trust_index": 0.95,
        "summary": "Провідне світове інформаційне агентство Reuters. Бездоганна репутація фактчекінгу.",
    },
    "apnews.com": {
        "trust_index": 0.95,
        "summary": "Associated Press — одне з найстаріших та найавторитетніших агентств новин у світі.",
    },
    "bbc.com": {
        "trust_index": 0.95,
        "summary": "BBC — глобальне авторитетне медіа з високим стандартом фактчекінгу та редакційної незалежності.",
    },
    "bbc.co.uk": {
        "trust_index": 0.95,
        "summary": "BBC (домен Великобританії). Ті самі стандарти якості, що й bbc.com.",
    },
    "nytimes.com": {
        "trust_index": 0.9,
        "summary": "The New York Times — провідне американське видання з високою журналістською репутацією.",
    },
    "washingtonpost.com": {
        "trust_index": 0.9,
        "summary": "The Washington Post — одне з найвпливовіших американських видань.",
    },
    "theguardian.com": {
        "trust_index": 0.85,
        "summary": "The Guardian — авторитетне британське видання. Має ліберальну редакційну позицію, але високий стандарт фактів.",
    },
    "aljazeera.com": {
        "trust_index": 0.75,
        "summary": "Al Jazeera — катарське міжнародне медіа. Якісна журналістика з можливим регіональним ухилом.",
    },
    "dw.com": {
        "trust_index": 0.9,
        "summary": "Deutsche Welle — німецьке міжнародне медіа. Висока якість та збалансованість репортажів.",
    },
    "france24.com": {
        "trust_index": 0.85,
        "summary": "France 24 — французьке міжнародне медіа. Надійне джерело з якісною аналітикою.",
    },
    "cnn.com": {
        "trust_index": 0.75,
        "summary": "CNN — великий американський телеканал. Надійний, але інколи демонструє редакційний ухил.",
    },
    "foxnews.com": {
        "trust_index": 0.45,
        "summary": "Fox News — американський телеканал з вираженою консервативною позицією. Змішана репутація щодо об'єктивності.",
    },
    "nbcnews.com": {
        "trust_index": 0.8,
        "summary": "NBC News — велике американське медіа з надійними стандартами журналістики.",
    },
    "abcnews.go.com": {
        "trust_index": 0.8,
        "summary": "ABC News — авторитетне американське медіа з високими редакційними стандартами.",
    },
    "cbsnews.com": {
        "trust_index": 0.8,
        "summary": "CBS News — одне з найстаріших американських телемереж з надійною журналістикою.",
    },
    "bloomberg.com": {
        "trust_index": 0.9,
        "summary": "Bloomberg — провідне фінансове та ділове медіа з високою точністю даних.",
    },
    "ft.com": {
        "trust_index": 0.9,
        "summary": "Financial Times — авторитетне британське ділове видання з бездоганною репутацією.",
    },
    "economist.com": {
        "trust_index": 0.9,
        "summary": "The Economist — впливовий британський тижневик. Високоякісна аналітика.",
    },
    "wsj.com": {
        "trust_index": 0.85,
        "summary": "The Wall Street Journal — провідне фінансове видання США. Надійне джерело ділових новин.",
    },
    "politico.com": {
        "trust_index": 0.8,
        "summary": "Politico — американське видання, що спеціалізується на політичних новинах. Надійне та фактологічне.",
    },
    "politico.eu": {
        "trust_index": 0.8,
        "summary": "Politico Europe — європейська версія Politico. Якісне висвітлення політики ЄС.",
    },
    "time.com": {
        "trust_index": 0.85,
        "summary": "Time Magazine — культове американське видання з тривалою історією якісної журналістики.",
    },
    # Fact-checking organizations.
    "snopes.com": {
        "trust_index": 0.9,
        "summary": "Snopes — одна з найстаріших фактчекінгових платформ у світі.",
    },
    "factcheck.org": {
        "trust_index": 0.9,
        "summary": "FactCheck.org — незалежна фактчекінгова організація при Університеті Пенсільванії.",
    },
    "politifact.com": {
        "trust_index": 0.85,
        "summary": "PolitiFact — лауреат Пулітцерівської премії за фактчекінг політичних заяв.",
    },
    "voxukraine.org": {
        "trust_index": 0.9,
        "summary": "VoxUkraine — українська аналітична платформа з фактчекінговим проєктом. Висока достовірність.",
    },
    "stopfake.org": {
        "trust_index": 0.85,
        "summary": "StopFake — український проєкт з протидії дезінформації. Спеціалізується на викритті фейків.",
    },
    # Major European newspapers.
    "lemonde.fr": {
        "trust_index": 0.9,
        "summary": "Le Monde — провідне французьке видання з високою репутацією та аналітичним підходом.",
    },
    "spiegel.de": {
        "trust_index": 0.85,
        "summary": "Der Spiegel — впливове німецьке видання. Відоме розслідувальною журналістикою.",
    },
    "elpais.com": {
        "trust_index": 0.85,
        "summary": "El País — найбільша іспанська газета з високим стандартом журналістики.",
    },
    "corriere.it": {
        "trust_index": 0.8,
        "summary": "Corriere della Sera — провідне італійське видання з великою історією та надійною репутацією.",
    },
    # Russian state media, conspiracy and hyper-partisan sites (low trust).
    "rt.com": {
        "trust_index": 0.1,
        "summary": "RT (Russia Today) — російське державне медіа, визнане інструментом пропаганди у багатьох країнах.",
    },
    "tass.com": {
        "trust_index": 0.15,
        "summary": "ТАСС — російське державне агентство. Транслює офіційну позицію Кремля.",
    },
    "ria.ru": {
        "trust_index": 0.1,
        "summary": "РИА Новости — російське державне агентство з систематичною дезінформацією.",
    },
    "sputniknews.com": {
        "trust_index": 0.1,
        "summary": "Sputnik — російське державне медіа, заблоковане в ЄС за поширення дезінформації.",
    },
    "infowars.com": {
        "trust_index": 0.05,
        "summary": "InfoWars — американський сайт конспірологічних теорій з вкрай низькою достовірністю.",
    },
    "breitbart.com": {
        "trust_index": 0.3,
        "summary": "Breitbart — американське ультраправе медіа з документованим ухилом та маніпулятивними заголовками.",
    },
}


def find_local_reputation(domain: str) -> DomainRecord | None:
    """Look up a domain in the local table, walking up from subdomains to parent domains.

    For example, `m.bbc.com` resolves to the `bbc.com` entry. The lookup is
    case-insensitive and ignores a `www.` prefix and leading or trailing dots.

    Args:
        domain: Host name to look up.

    Returns:
        The reputation entry, or None if neither the domain nor a parent domain is known.
    """
    host = domain.lower().strip(".").removeprefix("www.")

    # Try the full host first, then each parent domain; a bare TLD is never matched.
    labels = host.split(".")
    for start in range(len(labels) - 1):
        record = LOCAL_DOMAINS_REPUTATION.get(".".join(labels[start:]))
        if record:
            return record
    return None
