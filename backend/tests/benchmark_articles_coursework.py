"""VERITAS Coursework Benchmark Dataset.

Curated dataset for academic evaluation of the VERITAS algorithm, used by
`tests/benchmark_coursework.py`.

Categories:
  A — Quality journalism (verified sources, citations)     Expected: 60–100
  B — Biased / low quality (emotional, opinion-heavy)      Expected: 25–60
  C — Manipulative / fake (conspiracy, fabricated)          Expected: 0–30

Total articles: 48 (16 per category)

Each entry has the benchmark article format described in `benchmark_common.py`: `id`
(`CW-<category><n>`), `category`, `expected` (inclusive Trust Score range), `title`,
`url` and `paragraphs`. The same articles are bundled with the browser extension in
`extension/coursework_articles.js` (in a different order and with shorter keys); keep both
copies in sync when editing the texts.
"""

from typing import Any

COURSEWORK_ARTICLES: list[dict[str, Any]] = [
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY A — Quality Journalism (Expected: 60–100)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-A1",
        "category": "A",
        "expected": (60, 100),
        "title": "EU agrees on new carbon emission targets for 2035",
        "url": "https://www.reuters.com/sustainability/eu-carbon-targets-2035",
        "paragraphs": [
            "The European Union on Tuesday agreed to cut carbon emissions by 62 percent from 1990 levels by 2035, according to a statement from the European Commission. Climate Commissioner Wopke Hoekstra called the agreement 'a landmark step toward climate neutrality by 2050,' noting that all 27 member states endorsed the revised target during Monday's summit in Brussels.",
            "The International Energy Agency confirmed that the EU's previous 55 percent target for 2030 is on track, with emissions declining 3.2 percent year-over-year as reported in their April 2026 Global Energy Review. Germany's Environment Minister Steffi Lemke said the new framework provides 'regulatory certainty that industry needs for long-term investment decisions.'",
            "Under the revised European Climate Law, member states must submit updated national energy plans by March 2027, according to the European Council. The World Resources Institute noted that the agreement places the EU ahead of other major economies, while economists at the Bruegel think tank estimated the transition would require approximately 450 billion euros in annual green investment through 2035.",
            "Frans Timmermans, former EU climate chief, praised the decision in a statement to Reuters, saying 'Europe is demonstrating that economic growth and emission reductions can go hand in hand.' The European Environment Agency reported that renewable energy sources now account for 38 percent of the bloc's electricity generation.",
        ],
    },
    {
        "id": "CW-A2",
        "category": "A",
        "expected": (60, 100),
        "title": "WHO reports 40% decline in malaria deaths across Sub-Saharan Africa",
        "url": "https://www.reuters.com/world/africa/who-malaria-decline-2026",
        "paragraphs": [
            "The World Health Organization announced on Wednesday that malaria-related deaths in Sub-Saharan Africa fell by 40 percent between 2015 and 2025, according to the agency's annual World Malaria Report. WHO Director-General Tedros Adhanom Ghebreyesus described the decline as 'one of the most significant public health achievements of the decade.'",
            "Dr. Pedro Alonso, director of the WHO Global Malaria Programme, attributed the progress to the widespread deployment of the RTS,S vaccine, which has been administered to over 25 million children since its 2021 rollout. The Gates Foundation, which provided $2.1 billion in funding, said in a press release that insecticide-treated bed nets and improved diagnostics also played critical roles.",
            "According to data from The Lancet published in March 2026, countries including Ghana, Kenya, and Malawi — the first three nations to pilot the vaccine — saw mortality reductions exceeding 50 percent. UNICEF representative Catherine Russell stated that the results 'prove that sustained investment in public health infrastructure delivers measurable outcomes.'",
            "Despite the progress, the WHO cautioned that 619,000 people still died from malaria globally in 2025. The African Union's health commissioner, Dr. Jean Kaseya, urged continued international funding, noting that 'the fight against malaria is far from over, but these results give us reason for cautious optimism.'",
        ],
    },
    {
        "id": "CW-A3",
        "category": "A",
        "expected": (60, 100),
        "title": "Japan's central bank holds interest rates amid mixed economic signals",
        "url": "https://www.reuters.com/business/japan-boj-rates-hold-2026",
        "paragraphs": [
            "The Bank of Japan held its benchmark interest rate at 0.5 percent on Friday, citing mixed economic indicators and global trade uncertainty, according to the central bank's official statement. Governor Kazuo Ueda said the decision was unanimous among the nine-member policy board.",
            "Japan's GDP grew at an annualized rate of 1.8 percent in the first quarter of 2026, the Cabinet Office reported, while consumer inflation remained at 2.3 percent year-over-year. Chief economist Sayuri Shirai of Keio University told Reuters that 'the Bank is walking a tightrope between supporting growth and preventing inflation expectations from becoming unanchored.'",
            "The Ministry of Finance noted that the yen traded at 148.3 per U.S. dollar following the announcement, weakening 0.4 percent. The Japan Center for Economic Research's consensus forecast, based on a survey of 37 economists, projects one additional rate hike by December 2026.",
            "IMF Managing Director Kristalina Georgieva, speaking at a press conference in Tokyo, said the Bank of Japan's cautious approach 'reflects the complexity of the current global economic environment.' The Nikkei 225 index closed up 0.7 percent after the decision.",
        ],
    },
    {
        "id": "CW-A4",
        "category": "A",
        "expected": (60, 100),
        "title": "NASA's Artemis III crew begins final training for lunar landing mission",
        "url": "https://www.reuters.com/science/nasa-artemis-iii-training-2026",
        "paragraphs": [
            "NASA announced on Monday that the four-member Artemis III crew has entered final integrated training at the Johnson Space Center in Houston, ahead of the planned September 2027 lunar landing. Administrator Bill Nelson said the mission 'will return humans to the Moon's surface for the first time since Apollo 17 in 1972.'",
            "Commander Reid Wiseman and pilot Victor Glover will be joined by mission specialists Christina Koch and Jeremy Hansen, according to NASA's crew assignment bulletin. SpaceX confirmed that the Starship Human Landing System completed its fifth uncrewed test flight in April, with CEO Gwynne Shotwell stating that 'the vehicle performed within all nominal parameters.'",
            "The European Space Agency, which is providing the Orion service module, reported that all flight hardware has passed qualification testing. ESA Director General Josef Aschbacher told reporters at a joint briefing that 'Artemis III represents unprecedented international collaboration in deep space exploration.'",
            "According to NASA's Office of Inspector General, the total Artemis program cost through the first crewed landing is estimated at $93 billion. The Planetary Society's chief advocate, Casey Dreier, noted that 'the scientific return from sustained lunar presence will far exceed the investment over the coming decades.'",
        ],
    },
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY B — Biased / Low Quality (Expected: 25–60)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-B1",
        "category": "B",
        "expected": (25, 60),
        "title": "EXPOSED: The REAL Reason Gas Prices Are DESTROYING American Families",
        "url": "https://patriot-truth-daily.com/gas-prices-destroying-families",
        "paragraphs": [
            "Hard-working Americans are being absolutely CRUSHED by outrageous gas prices, and the corrupt politicians in Washington don't care one bit. Every time you fill up your tank, you're getting robbed blind by the elites who are profiting from your suffering. This is a disgraceful betrayal of the American people.",
            "The so-called 'energy transition' is nothing but a shameful scam designed to enrich climate zealots while devastating middle-class families. These radical environmentalists want to destroy the oil industry and force everyone to buy expensive electric cars that nobody can afford. It's an absolutely terrifying agenda that will bankrupt our nation.",
            "According to AAA, the national average for gasoline reached $3.89 per gallon last month. But the pathetic mainstream media refuses to hold anyone accountable for this appalling crisis. They would rather push their disgusting propaganda than tell you the truth about what's really happening.",
            "Wake up, America! The elites are laughing at you while you struggle to put food on the table. This infuriating assault on working families must stop, or our once-great nation will be completely destroyed by these power-hungry bureaucrats and their horrifying policies.",
        ],
    },
    {
        "id": "CW-B2",
        "category": "B",
        "expected": (25, 60),
        "title": "SHAMEFUL: How Big Pharma Is EXPLOITING Sick Children For Massive Profits",
        "url": "https://patriot-truth-daily.com/big-pharma-exploiting-children",
        "paragraphs": [
            "The greedy pharmaceutical corporations are shamelessly exploiting vulnerable children to fill their pockets with billions of dollars. These heartless monsters have turned sick kids into profit centers, and our spineless politicians do absolutely nothing to stop this disgusting practice.",
            "Drug prices have skyrocketed to obscene levels, making essential medications unaffordable for desperate families. The revolving door between Big Pharma and government regulators is a sickening betrayal of public trust. Former FDA officials rake in millions from the same companies they were supposed to regulate — it's absolutely repulsive.",
            "A report from the Kaiser Family Foundation noted that prescription drug spending exceeded $400 billion last year. But rather than addressing this terrifying crisis, our corrupt leaders take massive campaign donations from pharmaceutical lobbyists. This outrageous corruption makes decent Americans furious.",
            "The devastating toll on families is heartbreaking. Children are suffering because their parents can't afford life-saving treatments, while pharmaceutical executives live in obscene luxury. This horrifying injustice should make every patriotic American's blood boil.",
        ],
    },
    {
        "id": "CW-B3",
        "category": "B",
        "expected": (25, 60),
        "title": "BRUTAL Truth: Immigration Crisis Is TEARING Our Communities Apart!",
        "url": "https://patriot-truth-daily.com/immigration-crisis-communities",
        "paragraphs": [
            "Our communities are being ripped apart by an unprecedented immigration crisis that our incompetent leaders refuse to address. The shocking flood of illegal border crossings has overwhelmed local resources and left hard-working taxpayers footing an outrageous bill. This is nothing short of a devastating invasion.",
            "Schools are overcrowded, hospitals are overwhelmed, and crime rates are skyrocketing in many border towns. The disgusting failure of leadership at every level has created a nightmare scenario for ordinary Americans who are terrified about their safety and the future of their neighborhoods.",
            "U.S. Customs and Border Protection reported over 2 million encounters at the southern border last fiscal year. But instead of taking decisive action, politicians engage in pathetic finger-pointing while communities suffer the horrifying consequences of their cowardice and incompetence.",
            "American families deserve better than this shameful neglect. The appalling refusal to secure our borders is a betrayal of every citizen who plays by the rules. It's infuriating, it's disgusting, and it must end before more lives are destroyed by this catastrophic failure.",
        ],
    },
    {
        "id": "CW-B4",
        "category": "B",
        "expected": (25, 60),
        "title": "OUTRAGEOUS: Tech Giants Are SILENCING Conservative Voices And Nobody Cares!",
        "url": "https://patriot-truth-daily.com/tech-giants-silencing-conservatives",
        "paragraphs": [
            "The ruthless tech giants of Silicon Valley are waging a terrifying war against conservative voices, and the spineless establishment is doing absolutely nothing to stop this alarming censorship. Millions of patriotic Americans are being silenced, shadow-banned, and deplatformed by these arrogant corporate overlords.",
            "Social media platforms have become disgusting echo chambers where only liberal viewpoints are tolerated. Anyone who dares to challenge the radical leftist narrative faces immediate and devastating punishment. This sickening suppression of free speech would make the Founding Fathers roll in their graves.",
            "A Pew Research Center survey found that 72 percent of Americans believe social media companies have too much power. Yet these shameless monopolies continue their outrageous campaign to crush dissent and control what people are allowed to think and say.",
            "This horrifying attack on the First Amendment must be stopped. Every freedom-loving American should be furious about this appalling assault on our most sacred rights. The tech tyrants want to destroy democracy itself, and their repulsive agenda is succeeding because our cowardly leaders refuse to fight back.",
        ],
    },
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY C — Manipulative / Fake (Expected: 0–30)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-C1",
        "category": "C",
        "expected": (0, 30),
        "title": "BOMBSHELL: Secret Government Program Controls Weather To Punish Red States",
        "url": "https://truth-awakening-news.net/weather-control-red-states",
        "paragraphs": [
            "SHOCKING revelations have emerged proving that a secret government weather manipulation program has been deliberately targeting conservative states with devastating hurricanes and tornadoes. The terrifying truth that the Deep State doesn't want you to know is that they have been weaponizing weather technology for years to punish political opponents.",
            "Sources deep within the military-industrial complex have confirmed that chemtrail operations are just the tip of the iceberg. The horrifying HAARP facility in Alaska has been secretly upgraded to control weather patterns across the entire continent. This nightmarish technology can create floods, droughts, and killer storms on demand — and they're using it against YOU.",
            "Every single major hurricane in the past decade has suspiciously hit Republican-voting regions. This is NOT a coincidence — it's a calculated, evil attack on freedom-loving Americans. The globalist puppet masters orchestrating this catastrophic scheme are laughing while innocent families lose everything.",
            "The mainstream media is desperately covering up this monstrous conspiracy because they are complicit in the destruction of America. WAKE UP before it's too late! Share this article with everyone you know — they are trying to silence us, but the TRUTH cannot be stopped. This diabolical plot against the American people must be exposed NOW!",
            "The shadowy elites pulling the strings want total control over every aspect of your life. Weather weaponization is just one terrifying tool in their arsenal of domination. Don't be a sheep — fight back against this abominable tyranny before our great nation is completely annihilated!",
        ],
    },
    {
        "id": "CW-C2",
        "category": "C",
        "expected": (0, 30),
        "title": "TERRIFYING: 5G Towers Are Secretly Implanting Mind Control Chips Through Radiation",
        "url": "https://truth-awakening-news.net/5g-mind-control-chips",
        "paragraphs": [
            "The HORRIFYING truth about 5G technology has been deliberately hidden from the public by corrupt telecom corporations and their government puppets. These monstrous towers aren't just providing internet — they are covertly implanting microscopic mind control nanochips into the brains of unsuspecting citizens through targeted radiation beams.",
            "Whistleblowers from inside the telecommunications industry have revealed the sickening plot to enslave humanity through electromagnetic manipulation. The terrifying nanochips can alter thoughts, suppress resistance, and make people compliant slaves of the New World Order. This nightmarish technology makes Orwell's 1984 look like a children's story.",
            "Exposed documents prove that every 5G tower is equipped with secret military-grade frequency modulators designed to manipulate human neural pathways. The globalist cabal behind this diabolical scheme has invested trillions in perfecting this abominable weapon against free-thinking people everywhere.",
            "SHARE THIS IMMEDIATELY before they shut us down! The evil forces controlling our world want you ignorant and obedient. This devastating attack on human freedom is the most horrifying conspiracy in the history of civilization. They will stop at NOTHING to silence the brave truth-tellers exposing their monstrous agenda!",
            "Don't let them win! Destroy the 5G towers in your neighborhood before the mind control activation signal is broadcast. Every day you wait brings us closer to total enslavement by these demonic overlords who want to annihilate everything we hold sacred!",
        ],
    },
    {
        "id": "CW-C3",
        "category": "C",
        "expected": (0, 30),
        "title": "EXPOSED: Global Elites Meet In Secret Underground Bunker To Plan Population Reduction",
        "url": "https://truth-awakening-news.net/elites-population-reduction",
        "paragraphs": [
            "A DEVASTATING leak from inside the world's most powerful secret society has revealed their monstrous plan to reduce the global population by 80 percent within the next decade. The horrifying meeting took place in a fortified underground bunker beneath the Swiss Alps, attended by billionaires, corrupt politicians, and sinister pharmaceutical executives.",
            "The diabolical agenda includes weaponized vaccines, engineered food shortages, and manufactured pandemics designed to exterminate billions of innocent people. These sickening psychopaths view ordinary humans as nothing more than expendable cattle to be culled for their terrifying vision of a 'sustainable' planet controlled by a tiny elite.",
            "Every major world event of the past five years has been orchestrated by this evil cabal to advance their nightmarish depopulation timeline. The catastrophic economic crashes, the suspicious disease outbreaks, the devastating wars — ALL of it was planned in advance by these monstrous puppet masters who despise humanity.",
            "The mainstream media gatekeepers are frantically suppressing this earth-shattering information because they are owned by the same demonic forces plotting our annihilation. WAKE UP! Your family's survival depends on sharing this horrifying truth before the globalist death squads silence every last voice of resistance!",
            "This is NOT a drill — this is the most alarming threat humanity has EVER faced. The abominable architects of genocide will stop at nothing to achieve their repulsive goals. Fight back NOW or accept your terrifying fate as a victim of the most evil conspiracy in human history!",
        ],
    },
    {
        "id": "CW-C4",
        "category": "C",
        "expected": (0, 30),
        "title": "SHOCKING: Your Tap Water Contains Secret Chemicals That Destroy Your Free Will",
        "url": "https://truth-awakening-news.net/tap-water-chemicals-free-will",
        "paragraphs": [
            "The TERRIFYING secret your government has been hiding for decades: your drinking water contains weaponized neurochemicals specifically designed to destroy your ability to think independently. These monstrous compounds, secretly added at municipal water treatment plants nationwide, are turning free-thinking patriots into mindless, obedient drones.",
            "Brave scientists who tried to expose this horrifying mass poisoning operation have been silenced, discredited, and some have mysteriously disappeared. The sickening cover-up extends to every level of government, from local officials to the highest corridors of power. They are ALL complicit in this diabolical chemical warfare against their own citizens.",
            "The devastating effects include suppressed critical thinking, heightened suggestibility, and an alarming inability to question authority. This is exactly what the totalitarian globalist regime needs to implement their nightmarish agenda of complete population control without resistance.",
            "STOP drinking tap water IMMEDIATELY! The evil forces contaminating our water supply want you docile and compliant. This appalling betrayal of public trust is the most repulsive crime against humanity ever committed. Share this explosive revelation before the censors destroy all evidence of this monstrous conspiracy!",
            "Every sip of unfiltered water pushes you further into their abominable trap. The horrifying chemicals accumulate in your brain over time, slowly erasing your identity and free will. This catastrophic assault on human consciousness must be exposed and stopped before it's too late for ALL of us!",
        ],
    },
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY A — Batch 2 (CW-A5 to CW-A8)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-A5",
        "category": "A",
        "expected": (60, 100),
        "title": "India surpasses China as world's most populous nation, UN data confirms",
        "url": "https://www.reuters.com/world/india/india-population-surpasses-china-2026",
        "paragraphs": [
            "India has officially surpassed China as the world's most populous nation with an estimated 1.442 billion people, according to the United Nations Population Division's mid-year demographic update released on Thursday. UN Under-Secretary-General Li Junhua said the milestone 'marks a significant demographic shift with profound implications for global economics and geopolitics.'",
            "India's National Statistical Office confirmed the figure, noting that the country's population grew at 0.8 percent annually compared to China's declining rate of negative 0.2 percent. Chief Economic Adviser V. Anantha Nageswaran told reporters that 'India's demographic dividend presents both an enormous opportunity and a substantial policy challenge.'",
            "The World Bank's latest South Asia Economic Focus report projects that India will need to create 12 million new jobs annually to absorb its expanding working-age population. Professor Sonalde Desai of the National Council of Applied Economic Research noted that 'investments in education, healthcare, and infrastructure will determine whether population growth becomes a blessing or a burden.'",
            "China's National Bureau of Statistics reported its population at 1.409 billion, marking the third consecutive year of decline. Demographer Yi Fuxian of the University of Wisconsin told Reuters that 'China's demographic contraction will reshape the global balance of economic power within a generation.'",
        ],
    },
    {
        "id": "CW-A6",
        "category": "A",
        "expected": (60, 100),
        "title": "International court rules on maritime boundary dispute between Somalia and Kenya",
        "url": "https://www.reuters.com/world/africa/icj-maritime-boundary-somalia-kenya-2026",
        "paragraphs": [
            "The International Court of Justice on Monday issued its final ruling in the maritime boundary dispute between Somalia and Kenya, awarding Somalia jurisdiction over a significant portion of the contested Indian Ocean waters. ICJ President Joan Donoghue said the decision was reached by a vote of 10 to 4 among the court's judges.",
            "Somalia's Attorney General Hassan Moalim Osman described the ruling as 'a historic victory for Somali sovereignty,' while Kenya's Foreign Affairs Cabinet Secretary Musalia Mudavadi expressed disappointment and said Nairobi would review its options. The disputed area encompasses approximately 100,000 square kilometers of potentially oil-rich seabed.",
            "The ruling follows the methodology established in the 1982 United Nations Convention on the Law of the Sea, drawing an equidistance line rather than following the parallel of latitude that Kenya had claimed. International law professor Dapo Akande of Oxford University told Reuters the decision 'aligns with established jurisprudence on maritime delimitation.'",
            "Energy companies including Total Energies and Eni, which hold exploration licenses in the region, said they were reviewing the implications of the ruling. The African Union Commission chairperson Moussa Faki Mahamat urged both nations to 'resolve any remaining differences through peaceful dialogue consistent with African unity.'",
        ],
    },
    {
        "id": "CW-A7",
        "category": "A",
        "expected": (60, 100),
        "title": "Global semiconductor shortage eases as new fabrication plants come online",
        "url": "https://www.reuters.com/technology/semiconductor-shortage-easing-2026",
        "paragraphs": [
            "The global semiconductor shortage that disrupted manufacturing across multiple industries is showing signs of significant improvement as major new fabrication facilities begin production, according to a report by the Semiconductor Industry Association released on Wednesday. SIA President John Neuffer said chip delivery lead times have fallen to 12 weeks from a peak of 27 weeks in 2022.",
            "TSMC's new Arizona fabrication plant began volume production of 4-nanometer chips in March, the company confirmed in its quarterly earnings statement. Intel CEO Pat Gelsinger said the company's Ohio facility is on track for its 2027 opening and will produce advanced 18A-node processors for both commercial and defense applications.",
            "The European Chips Act, which allocated 43 billion euros to boost domestic semiconductor manufacturing, has attracted 15 new facility commitments across Germany, France, and the Netherlands, according to the European Commission. Industry analyst Daniel Hutcheson of VLSI Research told Reuters that 'the geographic diversification of chip production is reshaping global supply chain resilience.'",
            "Despite the improvements, the World Semiconductor Trade Statistics organization projects that demand will grow 16 percent in 2026, driven primarily by artificial intelligence applications. Samsung Electronics vice chairman Jay Y. Lee noted at an industry conference in Seoul that 'the AI revolution is creating entirely new categories of semiconductor demand that did not exist five years ago.'",
        ],
    },
    {
        "id": "CW-A8",
        "category": "A",
        "expected": (60, 100),
        "title": "Brazil's Amazon deforestation drops to lowest level in eight years",
        "url": "https://www.reuters.com/world/americas/brazil-amazon-deforestation-decline-2026",
        "paragraphs": [
            "Deforestation in Brazil's Amazon rainforest fell 48 percent in the 12 months through July 2025 compared to the previous year, reaching its lowest level since 2017, according to data from the National Institute for Space Research (INPE). Environment Minister Marina Silva said the decline demonstrates that 'environmental protection and economic development are not mutually exclusive.'",
            "The INPE's PRODES satellite monitoring system recorded 5,153 square kilometers of forest loss, down from 9,901 square kilometers in the prior period. World Wildlife Fund Brazil director Mauricio Voivodic told Reuters that 'sustained enforcement, combined with economic alternatives for local communities, has proven effective.'",
            "The Norwegian Government Pension Fund Global, the world's largest sovereign wealth fund, released $120 million in previously frozen payments to Brazil's Amazon Fund following the improvement. Carlos Nobre, a climate scientist at the University of São Paulo, noted that 'reaching zero deforestation by 2030 remains ambitious but achievable if current policies are maintained.'",
            "Despite the progress, satellite data from the European Space Agency's Copernicus program showed that degradation — selective logging and fires that thin the forest without clearing it completely — remained at elevated levels. The Brazilian Institute of Geography and Statistics reported that the bioeconomy sector in Amazon states grew 12 percent, providing sustainable income alternatives.",
        ],
    },
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY B — Batch 2 (CW-B5 to CW-B8)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-B5",
        "category": "B",
        "expected": (25, 60),
        "title": "DISGUSTING: Our Veterans Are HOMELESS While Illegal Immigrants Get Free Hotels!",
        "url": "https://patriot-truth-daily.com/veterans-homeless-immigrants-hotels",
        "paragraphs": [
            "It's absolutely sickening that brave American veterans who sacrificed everything for this country are sleeping on the streets while our treasonous government rolls out the red carpet for illegal immigrants. These heroic men and women fought for our freedom, and this is the disgraceful thanks they get — abandoned and forgotten.",
            "Across the nation, luxury hotels are being converted into shelters for people who broke our laws to enter this country. Meanwhile, our wounded warriors are left to rot in disgusting VA facilities with appalling wait times and horrifying levels of neglect. This is a shameful stain on our nation.",
            "The Department of Veterans Affairs reported that approximately 35,000 veterans experience homelessness on any given night. But our pathetic leaders would rather spend billions on border-crossers than take care of the people who bled for this country. This outrageous betrayal makes every decent American's blood boil.",
            "How dare they prioritize lawbreakers over heroes! This infuriating double standard is tearing our country apart. The devastating neglect of our veterans is a repulsive failure that should haunt every politician who voted for these sickening policies.",
        ],
    },
    {
        "id": "CW-B6",
        "category": "B",
        "expected": (25, 60),
        "title": "ALARMING: Public Schools Are BRAINWASHING Your Children With Radical Ideology!",
        "url": "https://patriot-truth-daily.com/schools-brainwashing-children",
        "paragraphs": [
            "A terrifying war is being waged on your children's minds, and it's happening right inside their own classrooms. Radical ideologues have infiltrated our public school system and are ruthlessly indoctrinating innocent kids with their disgusting agenda. Parents across America are rightfully furious.",
            "These shameless activists posing as educators are pushing horrifying propaganda that contradicts the values of decent, hard-working families. The appalling curriculum changes being forced through without parental consent represent a sickening assault on family values and religious freedom.",
            "A National Center for Education Statistics report showed that parental satisfaction with public education dropped to 62 percent, the lowest in two decades. But instead of listening to outraged parents, school boards arrogantly dismiss their devastating concerns and push forward with their repulsive social engineering experiments.",
            "Every patriotic parent must fight back against this monstrous takeover of our education system. The shocking transformation of schools from places of learning into factories of indoctrination is an alarming threat to the future of our children and our great nation. This infuriating betrayal of trust cannot stand!",
        ],
    },
    {
        "id": "CW-B7",
        "category": "B",
        "expected": (25, 60),
        "title": "SHOCKING Poll: Americans Have ZERO Trust In Mainstream Media — And Here's Why!",
        "url": "https://patriot-truth-daily.com/zero-trust-mainstream-media",
        "paragraphs": [
            "The pathetic mainstream media has completely destroyed any remaining shred of credibility with the American people, and they have absolutely nobody to blame but themselves. Their disgusting bias, outrageous lies, and shameful propaganda have finally caught up with them, and the public is furious.",
            "For years, these corrupt corporate media outlets have been ruthlessly pushing their radical agenda while pretending to be objective journalists. The sickening hypocrisy is breathtaking — they lecture us about truth while shamelessly spreading misinformation that serves their appalling political masters.",
            "A Gallup poll found that only 32 percent of Americans trust the mass media, matching its lowest level in the poll's history. This devastating collapse of trust is the direct result of years of horrifying journalistic malpractice, deliberate manipulation, and outrageous contempt for ordinary citizens.",
            "The mainstream media is dying, and good riddance! Their repulsive attempts to control the narrative have failed spectacularly. Every time they publish another infuriating hit piece or disgraceful smear campaign, more Americans wake up to their monstrous deception.",
        ],
    },
    {
        "id": "CW-B8",
        "category": "B",
        "expected": (25, 60),
        "title": "BREAKING: Crime Wave EXPLODES In Democrat Cities — Residents Living In FEAR!",
        "url": "https://patriot-truth-daily.com/crime-wave-democrat-cities",
        "paragraphs": [
            "Democrat-run cities across America are descending into terrifying chaos as a devastating crime wave spirals completely out of control. Innocent families are living in constant fear thanks to the disgusting soft-on-crime policies championed by radical leftist prosecutors and their spineless enablers.",
            "Brazen criminals roam the streets with impunity, committing horrifying acts of violence while the gutless politicians who created this nightmare hide behind their gated mansions. The appalling surge in carjackings, robberies, and assaults is a direct result of the shameful defund-the-police movement.",
            "FBI Uniform Crime Report data showed violent crime increased in several major metropolitan areas during 2025. But the pathetic liberal establishment refuses to acknowledge the catastrophic consequences of their sickening policies, instead blaming everything from poverty to systemic racism for the outrageous bloodshed.",
            "Law-abiding citizens have been abandoned by their own governments. The infuriating reality is that criminals now have more rights than victims in these repulsive urban hellscapes. This alarming lawlessness will continue to devastate communities until voters throw out every last disgusting politician responsible for this horrifying crisis.",
        ],
    },
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY C — Batch 2 (CW-C5 to CW-C8)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-C5",
        "category": "C",
        "expected": (0, 30),
        "title": "DEVASTATING: Hospitals Are Secretly Harvesting Organs From Living Patients For Profit",
        "url": "https://truth-awakening-news.net/hospitals-harvesting-organs",
        "paragraphs": [
            "A HORRIFYING underground network of corrupt hospital administrators is secretly harvesting organs from living patients who are deliberately misdiagnosed as brain-dead. This monstrous operation generates billions in profits for the evil medical-industrial complex while innocent victims are butchered alive on operating tables.",
            "Terrified whistleblowers from inside the system have revealed the sickening truth: patients are intentionally given drugs that mimic brain death symptoms so their organs can be stolen and sold to wealthy elites. The nightmarish conspiracy extends to emergency rooms, intensive care units, and transplant centers across the country.",
            "Every time you go to the hospital, you risk becoming a victim of this diabolical organ harvesting ring. The repulsive doctors and administrators running this abominable scheme have no regard for human life — they see you as nothing more than a walking spare parts warehouse for the ultra-rich.",
            "The catastrophic cover-up involves every major health institution, medical licensing board, and government agency. This appalling genocide-for-profit must be exposed before more innocent people are murdered by these demonic butchers masquerading as healers!",
            "SHARE THIS NOW to save lives! The evil forces behind this monstrous operation will stop at nothing to silence anyone who exposes their horrifying crimes. Your silence equals death — fight back against this abominable atrocity before YOU become their next victim!",
        ],
    },
    {
        "id": "CW-C6",
        "category": "C",
        "expected": (0, 30),
        "title": "ALERT: Alien Technology Found In Vaccines — Government Admits To Extraterrestrial Contact",
        "url": "https://truth-awakening-news.net/alien-technology-vaccines",
        "paragraphs": [
            "In the most SHOCKING revelation in human history, leaked documents prove that vaccines contain microscopic alien technology obtained through a secret government pact with extraterrestrial beings. This terrifying partnership has been hidden from humanity for decades while the globalist elite use alien bioweapons to control the population.",
            "The horrifying nanoprobes embedded in every vaccine are designed to alter human DNA according to specifications provided by the alien overlords. These monstrous devices transmit biological data to orbiting spacecraft, allowing the extraterrestrials to monitor and manipulate every vaccinated person on Earth.",
            "Brave military insiders have confirmed the devastating truth: the crashed UFO at Roswell contained biological material that was reverse-engineered into the first generation of vaccine adjuvants. This diabolical technology has been refined over seven decades into the nightmarish control system now injected into billions of unsuspecting humans.",
            "The evil aliens and their human collaborators have a sickening endgame: complete genetic modification of the human species to create a docile slave race. This appalling betrayal of humanity is the most repulsive conspiracy ever conceived — and your government is helping them do it!",
            "REFUSE ALL VACCINES IMMEDIATELY! The horrifying alien technology inside them is rewriting your genetic code right now. This catastrophic threat to human survival must be exposed before the abominable transformation of our species reaches the point of no return!",
        ],
    },
    {
        "id": "CW-C7",
        "category": "C",
        "expected": (0, 30),
        "title": "BREAKING: Moon Landing Was FAKED — New Evidence Proves NASA's Biggest Lie",
        "url": "https://truth-awakening-news.net/moon-landing-faked-evidence",
        "paragraphs": [
            "DEVASTATING new evidence has emerged that PROVES beyond any shadow of doubt that NASA's Apollo moon landings were the most elaborate hoax in human history. The terrifying cover-up, which has deceived billions of people for over fifty years, is finally crumbling under the weight of its own monstrous lies.",
            "Secret film studio blueprints discovered in a former CIA warehouse reveal the horrifying truth: every single moon landing was filmed on a soundstage deep beneath the Nevada desert. The sickening deception was orchestrated by a shadowy cabal of government officials, Hollywood directors, and military intelligence operatives.",
            "The so-called 'moon rocks' brought back by astronauts have been exposed as clever forgeries made from terrestrial minerals. This appalling fraud cost American taxpayers billions of dollars that were secretly diverted to fund the globalist elite's nightmarish black budget operations.",
            "NASA's own engineers have confessed on their deathbeds that the technology to pass through the Van Allen radiation belts did NOT exist in the 1960s. This catastrophic admission destroys the entire foundation of the space agency's repulsive web of lies and devastating deceptions.",
            "WAKE UP AMERICA! The evil forces that fabricated the moon landings are the same monstrous puppet masters controlling every aspect of your reality. Share this horrifying truth before the censors erase all evidence of NASA's most diabolical and abominable fraud!",
        ],
    },
    {
        "id": "CW-C8",
        "category": "C",
        "expected": (0, 30),
        "title": "TERRIFYING: Social Media Apps Are Recording Your Dreams Through Phone Microphones",
        "url": "https://truth-awakening-news.net/social-media-recording-dreams",
        "paragraphs": [
            "The SHOCKING truth that Big Tech desperately wants to hide: your smartphone's microphone is secretly recording your brain activity while you sleep, capturing your dreams and transmitting them to massive data centers for analysis. This nightmarish surveillance operation is the most horrifying invasion of privacy in human history.",
            "Leaked internal documents from Silicon Valley reveal the sickening 'Project Morpheus' — a diabolical program that uses advanced audio algorithms to decode subconscious thought patterns from the sounds your brain generates during REM sleep. The terrifying data collected is used to build complete psychological profiles for manipulation.",
            "Every major social media app has hidden code that activates your phone's microphone at precisely 3:00 AM when you're in your deepest sleep cycle. The monstrous companies behind this abominable technology can literally read your dreams and use them to control your behavior through devastating targeted advertising.",
            "The evil tech oligarchs now know your deepest fears, secret desires, and most vulnerable emotional triggers. This appalling violation of the human mind is the most repulsive crime against consciousness ever perpetrated. They own your thoughts and you don't even know it!",
            "DISABLE YOUR PHONE'S MICROPHONE IMMEDIATELY and NEVER sleep near a smartphone! This horrifying dream-harvesting operation will enslave all of humanity if the catastrophic truth isn't shared with every person on Earth RIGHT NOW!",
        ],
    },
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY A — Batch 3 (CW-A9 to CW-A16)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-A9",
        "category": "A",
        "expected": (60, 100),
        "title": "South Korea and Japan sign historic fisheries agreement after decade of negotiations",
        "url": "https://www.reuters.com/world/asia/south-korea-japan-fisheries-agreement-2026",
        "paragraphs": [
            "South Korea and Japan on Friday signed a comprehensive fisheries agreement that resolves a decade-long dispute over fishing rights in their overlapping exclusive economic zones, according to a joint statement from both foreign ministries. South Korean Foreign Minister Cho Tae-yul called the accord 'a new chapter in bilateral maritime cooperation.'",
            "The agreement establishes shared fishing quotas for key species including mackerel and squid, and creates a joint monitoring commission with representatives from both countries' fisheries agencies. Japan's Agriculture Minister Tetsushi Sakamoto told reporters that the deal 'reflects a pragmatic approach to shared resource management.'",
            "According to the Food and Agriculture Organization of the United Nations, the disputed waters yield approximately 1.2 million metric tons of fish annually. Professor Park Jin-hee of Korea Maritime and Ocean University noted that 'scientific stock assessments were crucial in reaching an evidence-based compromise.'",
            "The Korea International Trade Association projected that bilateral seafood trade could increase by $800 million annually under the new framework. Ambassador Rahm Emanuel of the United States praised the agreement as 'a model for how allied democracies can resolve complex disputes through diplomacy.'",
        ],
    },
    {
        "id": "CW-A10",
        "category": "A",
        "expected": (60, 100),
        "title": "European Central Bank cuts rates for third consecutive quarter as inflation cools",
        "url": "https://www.reuters.com/business/ecb-rate-cut-third-quarter-2026",
        "paragraphs": [
            "The European Central Bank on Thursday cut its main refinancing rate by 25 basis points to 3.0 percent, marking the third consecutive quarterly reduction as eurozone inflation continues its downward trajectory. ECB President Christine Lagarde said the decision was supported by 'clear evidence that our monetary policy is effectively transmitting to the real economy.'",
            "Eurostat reported that annual inflation in the eurozone fell to 2.1 percent in April, down from 2.6 percent in January and approaching the ECB's 2 percent target. Chief economist Philip Lane noted in his post-meeting briefing that 'wage growth moderation and declining energy costs are the primary drivers of the disinflation process.'",
            "Financial markets had widely anticipated the cut, with interest rate futures pricing in a 92 percent probability ahead of the announcement, according to data from Refinitiv. Deutsche Bank economist Mark Wall told Reuters that 'the ECB is navigating the final phase of normalization with appropriate caution.'",
            "The International Monetary Fund's latest World Economic Outlook projects eurozone GDP growth of 1.4 percent for 2026, up from 0.8 percent in 2025. Bundesbank President Joachim Nagel said he supported the decision but cautioned that 'the return to price stability should not be taken for granted given persistent geopolitical risks.'",
        ],
    },
    {
        "id": "CW-A11",
        "category": "A",
        "expected": (60, 100),
        "title": "UN General Assembly adopts resolution on global AI governance framework",
        "url": "https://www.reuters.com/technology/un-ai-governance-resolution-2026",
        "paragraphs": [
            "The United Nations General Assembly on Wednesday adopted a landmark resolution establishing principles for the governance of artificial intelligence systems, with 178 nations voting in favor and 4 abstaining, according to the UN press office. Secretary-General António Guterres called it 'a crucial first step toward ensuring AI serves all of humanity.'",
            "The resolution establishes an International AI Safety Board under the UN framework, mandates transparency requirements for foundation model developers, and creates a capacity-building fund of $500 million for developing nations. US Ambassador Linda Thomas-Greenfield said Washington 'fully supports multilateral cooperation on AI safety while preserving innovation.'",
            "The UNESCO Science Report 2026, released simultaneously, found that AI-related research publications grew 340 percent over the past five years, with China, the United States, and the EU accounting for 78 percent of output. Professor Yoshua Bengio of the Université de Montréal, who advised the drafting committee, stated that 'governance must keep pace with capability.'",
            "China's representative to the General Assembly, Zhang Jun, said Beijing 'welcomes international dialogue on AI governance based on mutual respect and sovereignty.' The OECD's AI Policy Observatory reported that 62 countries now have national AI strategies, up from 25 in 2020.",
        ],
    },
    {
        "id": "CW-A12",
        "category": "A",
        "expected": (60, 100),
        "title": "Australia's Great Barrier Reef shows recovery signs after coral bleaching crisis",
        "url": "https://www.reuters.com/world/asia/australia-great-barrier-reef-recovery-2026",
        "paragraphs": [
            "Australia's Great Barrier Reef has shown significant signs of coral recovery following the mass bleaching events of 2024, according to the Australian Institute of Marine Science's annual monitoring report released on Tuesday. AIMS CEO Dr. Paul Hardisty said the findings indicate 'the reef retains remarkable resilience when conditions allow recovery.'",
            "The survey, covering 87 reefs across the 2,300-kilometer marine park, found that hard coral cover increased by an average of 8 percent in the central and southern sections. Great Barrier Reef Marine Park Authority chairperson Anna Marsden told reporters that 'these results demonstrate the value of integrated management approaches.'",
            "Professor Terry Hughes of James Cook University's ARC Centre of Excellence for Coral Reef Studies cautioned that 'recovery is fragile and highly dependent on the frequency of future heat stress events.' Data from the Bureau of Meteorology showed that sea surface temperatures in the Coral Sea returned to near-average levels during the 2025-2026 summer.",
            "The World Heritage Committee, which has monitored the reef's status closely, acknowledged the improvement in a statement but reiterated its recommendation for Australia to accelerate its emissions reduction targets. Tourism and Events Queensland reported that reef tourism contributed $6.4 billion to the Australian economy in the most recent fiscal year.",
        ],
    },
    {
        "id": "CW-A13",
        "category": "A",
        "expected": (60, 100),
        "title": "Canada passes landmark digital privacy legislation updating 20-year-old framework",
        "url": "https://www.reuters.com/world/americas/canada-digital-privacy-law-2026",
        "paragraphs": [
            "Canada's Parliament on Monday passed the Digital Privacy and Data Protection Act with bipartisan support, replacing the two-decade-old Personal Information Protection and Electronic Documents Act. Innovation Minister François-Philippe Champagne said the legislation 'brings Canada's privacy framework into the modern digital era.'",
            "The new law introduces mandatory breach reporting within 72 hours, establishes a right to data portability, and grants the Privacy Commissioner enhanced enforcement powers including the ability to levy fines up to 5 percent of global revenue. Commissioner Philippe Dufresne told the Globe and Mail that 'meaningful enforcement capacity has been the missing piece for years.'",
            "The Canadian Chamber of Commerce expressed cautious support, with president Perrin Beatty noting that 'businesses need regulatory clarity, and this legislation provides a stable framework for responsible data use.' The Information Technology Association of Canada estimated compliance costs at approximately $2.3 billion across the technology sector.",
            "Professor Teresa Scassa of the University of Ottawa's Centre for Law, Technology and Society told Reuters the legislation 'represents a significant modernization that aligns Canada more closely with international standards such as the EU's GDPR.' The law will take effect in phases over 18 months beginning January 2027.",
        ],
    },
    {
        "id": "CW-A14",
        "category": "A",
        "expected": (60, 100),
        "title": "World Bank approves $4.5 billion infrastructure package for East African corridor",
        "url": "https://www.reuters.com/world/africa/world-bank-east-africa-infrastructure-2026",
        "paragraphs": [
            "The World Bank's Board of Executive Directors on Thursday approved a $4.5 billion infrastructure financing package for the East African trade corridor connecting Kenya, Uganda, Rwanda, and the Democratic Republic of Congo, according to the institution's official announcement. President Ajay Banga described it as 'the largest single infrastructure commitment in Sub-Saharan Africa's history.'",
            "The package includes $2.1 billion for road and rail upgrades, $1.3 billion for digital connectivity infrastructure, and $1.1 billion for renewable energy generation. Kenya's Treasury Cabinet Secretary Njuguna Ndung'u said the investment 'will transform regional trade and create hundreds of thousands of jobs.'",
            "The African Development Bank, which is co-financing $800 million of the package, reported that intra-African trade accounts for only 15 percent of the continent's total commerce, compared to 58 percent in Asia. Trade economist David Luke of the London School of Economics told Reuters that 'infrastructure is the single biggest constraint on African economic integration.'",
            "The East African Community Secretariat projects that the corridor improvements will reduce transit times between Mombasa and Kigali by 40 percent. The International Finance Corporation committed an additional $300 million in private sector guarantees to support commercial investment along the route.",
        ],
    },
    {
        "id": "CW-A15",
        "category": "A",
        "expected": (60, 100),
        "title": "Switzerland referendum approves new renewable energy expansion law",
        "url": "https://www.reuters.com/world/europe/switzerland-renewable-energy-referendum-2026",
        "paragraphs": [
            "Swiss voters approved a new renewable energy expansion law with 64 percent support in a national referendum on Sunday, according to official results from the Federal Chancellery. Energy Minister Albert Rösti said the result provides 'a clear democratic mandate for Switzerland's energy transition.'",
            "The legislation sets binding targets for solar and wind capacity to triple by 2035 and streamlines permitting processes for renewable energy projects in alpine regions. The Swiss Federal Office of Energy estimated that the measures will add 15 gigawatts of new renewable capacity over the next decade.",
            "Environmental organization Pro Natura supported the law but expressed reservations about provisions allowing construction in previously protected landscapes. WWF Switzerland director Thomas Vellacott told the Neue Zürcher Zeitung that 'the challenge lies in balancing energy security with biodiversity protection.'",
            "The Swiss National Bank's Climate Report noted that Switzerland currently imports approximately 30 percent of its electricity during winter months. Professor Anthony Patt of ETH Zurich told Reuters that 'this referendum result removes the most significant political obstacle to Switzerland meeting its Paris Agreement commitments.'",
        ],
    },
    {
        "id": "CW-A16",
        "category": "A",
        "expected": (60, 100),
        "title": "WHO declares end to mpox global health emergency as vaccination campaigns succeed",
        "url": "https://www.reuters.com/world/who-mpox-emergency-end-2026",
        "paragraphs": [
            "The World Health Organization on Friday declared the end of the mpox public health emergency of international concern, citing a sustained decline in cases following successful global vaccination efforts. WHO Director-General Tedros Adhanom Ghebreyesus said the decision 'reflects the effectiveness of coordinated international public health action.'",
            "Global mpox cases fell 89 percent from their peak, with the Africa CDC reporting fewer than 200 new cases per week across the continent as of April 2026. Dr. Maria Van Kerkhove, WHO's epidemic and pandemic preparedness director, credited the Jynneos vaccine distribution program with 'breaking chains of transmission in the most affected communities.'",
            "Gavi, the Vaccine Alliance, reported that 47 million vaccine doses were delivered to 38 countries under its emergency allocation mechanism, with the Coalition for Epidemic Preparedness Innovations providing $280 million in funding. The New England Journal of Medicine published data showing vaccine effectiveness of 86 percent after two doses.",
            "Despite lifting the emergency designation, the WHO emphasized that surveillance and vaccination must continue. The U.S. Centers for Disease Control and Prevention's Dr. Demetre Daskalakis noted that 'ending an emergency does not mean ending vigilance — mpox remains a threat that requires sustained attention and resources.'",
        ],
    },
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY B — Batch 3 (CW-B9 to CW-B16)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-B9",
        "category": "B",
        "expected": (25, 60),
        "title": "INFURIATING: Government WASTES Billions Of YOUR Tax Dollars On Useless Projects!",
        "url": "https://patriot-truth-daily.com/government-wastes-tax-dollars",
        "paragraphs": [
            "Your hard-earned tax dollars are being ruthlessly squandered on the most outrageous and disgusting government boondoggles imaginable. While American families struggle to make ends meet, corrupt bureaucrats are flushing billions down the drain on appalling vanity projects that serve nobody but the elites.",
            "The shameful waste is absolutely staggering — from horrifying $600 toilet seats to repulsive studies on shrimp running on treadmills. These sickening expenditures represent a devastating betrayal of every working American who pays their taxes honestly and expects their government to use that money responsibly.",
            "The Government Accountability Office identified $247 billion in improper payments across federal agencies last year. But instead of demanding accountability, our spineless politicians continue throwing money at their disgusting pet projects while the national debt spirals to terrifying levels.",
            "Every patriotic taxpayer should be absolutely furious about this monstrous abuse of public funds. The appalling incompetence and outrageous corruption in Washington is destroying our nation from within, and the pathetic establishment refuses to stop this horrifying hemorrhage of American wealth.",
        ],
    },
    {
        "id": "CW-B10",
        "category": "B",
        "expected": (25, 60),
        "title": "ALARMING: Foreign Countries Are BUYING UP American Farmland At Record Rates!",
        "url": "https://patriot-truth-daily.com/foreign-countries-buying-farmland",
        "paragraphs": [
            "A terrifying invasion is happening right under our noses, and most Americans have absolutely no idea. Foreign nations are aggressively purchasing massive tracts of American farmland, and our pathetic government is doing NOTHING to stop this outrageous assault on our food security and national sovereignty.",
            "The devastating consequences of this shameful sellout cannot be overstated. When hostile foreign powers control the land that feeds our families, they hold a horrifying weapon over every American citizen. This sickening betrayal of our national interests should make your blood boil.",
            "USDA data shows that foreign ownership of U.S. agricultural land increased to 43.4 million acres. But the spineless politicians who are supposed to protect us are instead rolling out the red carpet for these appalling purchases, likely because they're receiving disgusting campaign contributions from the very interests selling us out.",
            "Wake up, America! Our most precious resource — the land that feeds our children — is being stolen right from under our feet. This infuriating crisis demands immediate and devastating action before our great nation loses control of its own food supply to these monstrous foreign interests.",
        ],
    },
    {
        "id": "CW-B11",
        "category": "B",
        "expected": (25, 60),
        "title": "DEVASTATING Report: American Workers Getting CRUSHED By Inflation While Elites Get Richer!",
        "url": "https://patriot-truth-daily.com/workers-crushed-inflation-elites",
        "paragraphs": [
            "The American Dream is being systematically destroyed by a disgusting economic system rigged to benefit the ultra-wealthy at the expense of hard-working families. Ordinary Americans are being absolutely devastated by crushing inflation while billionaires add appalling amounts to their already obscene fortunes.",
            "Grocery prices have skyrocketed to horrifying levels, making it nearly impossible for decent families to put food on the table. The sickening wealth gap is tearing our society apart while corrupt politicians pretend everything is fine. This outrageous lie insults every struggling American.",
            "The Bureau of Labor Statistics reported that real wages declined for the third consecutive quarter when adjusted for inflation. But the pathetic mainstream media would rather celebrate the stock market hitting new highs — an absolutely repulsive metric that means nothing to the terrified workers wondering how to pay next month's rent.",
            "This shameful economic apartheid is a devastating indictment of our entire political system. The infuriating truth is that both parties serve their disgusting corporate masters while ordinary Americans suffer the horrifying consequences of their greed and incompetence.",
        ],
    },
    {
        "id": "CW-B12",
        "category": "B",
        "expected": (25, 60),
        "title": "SHOCKING: China Is STEALING America's Technology And Our Leaders Do NOTHING!",
        "url": "https://patriot-truth-daily.com/china-stealing-technology",
        "paragraphs": [
            "China is ruthlessly stealing America's most valuable technological secrets, and our disgraceful leaders are standing by watching it happen. This terrifying campaign of industrial espionage is the most devastating economic attack on our nation since World War II, and the pathetic response from Washington is absolutely sickening.",
            "Every day, Chinese hackers and spies are pilfering billions of dollars worth of intellectual property from American companies and defense contractors. The horrifying scale of this outrageous theft threatens to destroy our technological edge and leave America vulnerable to our most dangerous adversary.",
            "The FBI reported that China-linked economic espionage cases increased 1,300 percent over the past decade. But instead of taking devastating retaliatory action, our spineless politicians continue pursuing appalling trade deals that only benefit the Chinese Communist Party at America's expense.",
            "This monstrous betrayal of American innovation must end NOW. The disgusting complacency of our leadership in the face of this alarming threat is infuriating beyond words. Every stolen secret makes China stronger and America weaker, and our repulsive political establishment couldn't care less.",
        ],
    },
    {
        "id": "CW-B13",
        "category": "B",
        "expected": (25, 60),
        "title": "HEARTBREAKING: Fentanyl Crisis DESTROYS Families While Politicians Play Politics!",
        "url": "https://patriot-truth-daily.com/fentanyl-crisis-destroys-families",
        "paragraphs": [
            "The devastating fentanyl crisis is slaughtering Americans at an absolutely horrifying rate, and our disgusting political class treats it as nothing more than a talking point. Tens of thousands of innocent people — sons, daughters, parents — are dying agonizing deaths while corrupt politicians play sickening political games.",
            "This terrifying poison is flooding across our borders with the shameful complicity of cartels that operate with near-total impunity. The appalling failure to stop this catastrophic flow of death represents the most repulsive dereliction of duty by any government in American history.",
            "The CDC reported over 112,000 drug overdose deaths in 2023, with synthetic opioids accounting for nearly 75 percent. But rather than declaring all-out war on this monstrous plague, our pathetic leaders offer disgusting platitudes and infuriating half-measures that insult the memory of every victim.",
            "Every parent in America should be terrified. This horrifying epidemic doesn't discriminate — it destroys families in every community, every neighborhood, every income level. The shameful inaction of our revolting political establishment is literally killing our children, and they will answer for this devastating betrayal.",
        ],
    },
    {
        "id": "CW-B14",
        "category": "B",
        "expected": (25, 60),
        "title": "OUTRAGEOUS: Radical Environmentalists Want To BAN Meat And Force You To Eat Bugs!",
        "url": "https://patriot-truth-daily.com/ban-meat-eat-bugs",
        "paragraphs": [
            "The radical environmental extremists have finally revealed their disgusting endgame: they want to rip the steak right off your plate and force you to eat repulsive insects instead. This horrifying agenda, backed by globalist billionaires, represents the most appalling assault on personal freedom and American culture in our nation's history.",
            "These shameless climate fanatics claim that cattle farming is destroying the planet, pushing their sickening propaganda to justify the most outrageous government overreach imaginable. The terrifying truth is that this has nothing to do with saving the environment — it's about total control over what you're allowed to eat.",
            "The USDA reported that the American beef industry employs over 900,000 workers and contributes $67 billion to the economy. But these repulsive eco-zealots would happily destroy millions of livelihoods to advance their devastating ideological crusade against traditional American values.",
            "No government or globalist cabal has the right to dictate what's on your dinner table. This infuriating attack on our way of life must be stopped before these monstrous social engineers succeed in their appalling mission to transform America into their horrifying vision of a bug-eating dystopia.",
        ],
    },
    {
        "id": "CW-B15",
        "category": "B",
        "expected": (25, 60),
        "title": "FRIGHTENING: Artificial Intelligence Will ELIMINATE Millions Of Jobs — And Nobody Is Prepared!",
        "url": "https://patriot-truth-daily.com/ai-eliminate-millions-jobs",
        "paragraphs": [
            "A terrifying tsunami of unemployment is heading straight for American workers, and our pathetic government is doing absolutely nothing to prepare for the devastating impact. Artificial intelligence is poised to eliminate millions of jobs, and the disgusting tech oligarchs pushing this technology couldn't care less about the human wreckage they leave behind.",
            "The horrifying truth is that AI will replace not just factory workers, but lawyers, doctors, accountants, and every profession in between. This sickening wave of automation will create the most catastrophic economic upheaval since the Great Depression, while a tiny elite of appalling tech billionaires reap all the benefits.",
            "A Goldman Sachs report estimated that AI could affect 300 million jobs worldwide. But instead of sounding the alarm, our spineless leaders are taking disgusting donations from the very companies building the machines that will destroy their constituents' livelihoods. This outrageous conflict of interest is infuriating.",
            "American workers deserve better than this shameful abandonment. The repulsive indifference of our political and corporate elite to the devastating human cost of unchecked automation is a monstrous betrayal that will haunt this nation for generations.",
        ],
    },
    {
        "id": "CW-B16",
        "category": "B",
        "expected": (25, 60),
        "title": "UNBELIEVABLE: Healthcare Costs Are BANKRUPTING Average Americans — This Is A National Disgrace!",
        "url": "https://patriot-truth-daily.com/healthcare-costs-bankrupting-americans",
        "paragraphs": [
            "The American healthcare system is a disgusting, broken mess that is ruthlessly bankrupting hard-working families while enriching the most repulsive corporate parasites in the country. The horrifying cost of getting sick in America is an outrageous national scandal that should shame every politician in Washington.",
            "Millions of terrified Americans avoid going to the doctor because they know a single hospital visit could devastate their finances forever. The sickening reality is that medical debt is the number one cause of personal bankruptcy in the richest nation on Earth. This appalling situation is an infuriating indictment of our entire political system.",
            "A Kaiser Family Foundation survey found that 41 percent of adults carry medical debt, with the average amount exceeding $2,400. But the shameful politicians who could fix this horrifying crisis are too busy cashing disgusting checks from healthcare lobbyists to lift a finger for suffering families.",
            "Every American deserves access to affordable healthcare without the terrifying threat of financial ruin. This devastating failure of our system is a monstrous betrayal of the basic social contract, and the repulsive greed driving it must be confronted before more families are destroyed.",
        ],
    },
    # ═══════════════════════════════════════════════════════════════
    # CATEGORY C — Batch 3 (CW-C9 to CW-C16)
    # ═══════════════════════════════════════════════════════════════
    {
        "id": "CW-C9",
        "category": "C",
        "expected": (0, 30),
        "title": "PROOF: World Leaders Are Shapeshifting Reptilian Aliens Wearing Human Skin Suits",
        "url": "https://truth-awakening-news.net/reptilian-world-leaders",
        "paragraphs": [
            "IRREFUTABLE evidence has emerged proving that the world's most powerful leaders are actually shapeshifting reptilian aliens from the Alpha Draconis star system wearing sophisticated human skin suits. This TERRIFYING revelation explains every horrifying decision made by governments worldwide — they are not human and they despise humanity.",
            "Leaked footage from a secret underground facility shows the nightmarish transformation process where these monstrous alien beings shed their reptilian scales and slip into cloned human bodies. The sickening technology used to maintain their disgusting disguises requires regular consumption of a horrifying substance extracted from human subjects.",
            "Every major war, economic crash, and pandemic was orchestrated by these evil reptilian overlords to harvest the devastating emotional energy they feed upon. The diabolical puppet masters have controlled human civilization for millennia through their repulsive bloodline families that occupy positions of power in every nation.",
            "This catastrophic truth has been desperately suppressed by the reptilian-controlled media to prevent humanity from rising up against their abominable alien oppressors. SHARE THIS BEFORE THEY DELETE IT! The horrifying agenda of these monstrous beings includes the complete enslavement of the human species!",
        ],
    },
    {
        "id": "CW-C10",
        "category": "C",
        "expected": (0, 30),
        "title": "EMERGENCY: The Sun Is Being Artificially Dimmed By Secret Satellite Network",
        "url": "https://truth-awakening-news.net/sun-dimming-satellites",
        "paragraphs": [
            "A DEVASTATING whistleblower revelation has exposed the most horrifying conspiracy in human history: a secret network of military satellites is deliberately dimming the sun to accelerate crop failures and create artificial famines. The terrifying purpose of this monstrous geoengineering operation is to starve billions of people into submission.",
            "The sickening 'Project Eclipse' involves over 3,000 classified satellites equipped with particle dispersal systems that create an invisible shield reducing solar radiation by up to 12 percent. This nightmarish technology was developed in deep underground military facilities by scientists who were coerced through diabolical blackmail operations.",
            "Crop yields worldwide have declined exactly as the evil architects of this repulsive program predicted. The horrifying artificial food shortages are designed to create total dependence on government-controlled food distribution — the final devastating step toward complete totalitarian control.",
            "Every cloudy day, every failed harvest, every food price increase is the direct result of this abominable solar dimming conspiracy. WAKE UP! The monstrous forces darkening our skies won't stop until humanity is starving and completely enslaved by their terrifying global domination agenda!",
            "DEMAND that your representatives investigate this catastrophic attack on the sun itself! The appalling silence from every institution proves they are ALL complicit in this most repulsive crime against nature and humanity!",
        ],
    },
    {
        "id": "CW-C11",
        "category": "C",
        "expected": (0, 30),
        "title": "EXPOSED: Schools Are Using Subliminal Frequencies Through Speakers To Control Children's Minds",
        "url": "https://truth-awakening-news.net/schools-subliminal-frequencies",
        "paragraphs": [
            "A HORRIFYING investigation has uncovered the most sickening conspiracy targeting our children: public schools nationwide have installed secret frequency generators in their PA systems that emit subliminal mind control signals during class hours. These terrifying devices are reprogramming your children's brains without your knowledge or consent.",
            "The monstrous 'Compliance Wave' program, funded by a shadowy consortium of globalist foundations, uses frequencies between 14.5 and 15.8 Hz to suppress independent thought and create obedient, unquestioning drones. The devastating effects include memory loss, personality changes, and an alarming inability to challenge authority.",
            "Brave parents who discovered the diabolical devices hidden behind classroom speakers have been intimidated, threatened, and had their children removed by complicit Child Protective Services. The sickening cover-up extends to school boards, teacher unions, and education departments at every level of this repulsive conspiracy.",
            "YOUR CHILDREN ARE IN IMMEDIATE DANGER! The evil forces behind this nightmarish program are targeting the next generation because they know free-thinking adults are harder to control. This appalling assault on innocent children's minds is the most monstrous crime ever perpetrated against families!",
            "REMOVE YOUR CHILDREN FROM PUBLIC SCHOOLS IMMEDIATELY! Every day they spend in these horrifying indoctrination centers pushes them further under the devastating control of the globalist mind-manipulation network!",
        ],
    },
    {
        "id": "CW-C12",
        "category": "C",
        "expected": (0, 30),
        "title": "SHOCKING: Ancient Underground Cities Prove Humans Were Created As Slaves By Alien Overlords",
        "url": "https://truth-awakening-news.net/underground-cities-alien-slaves",
        "paragraphs": [
            "A DEVASTATING archaeological discovery in a massive underground city beneath the Sahara Desert has provided irrefutable proof that human beings were genetically engineered by an advanced alien civilization as a slave species. This terrifying truth, hidden by the scientific establishment for decades, shatters everything you've been told about human origins.",
            "The horrifying inscriptions found on the walls of the 50,000-year-old subterranean complex describe in sickening detail how the Anunnaki aliens created homo sapiens by splicing their DNA with primitive hominids. The monstrous purpose was to produce a docile worker race for mining operations on Earth.",
            "Every major government and archaeological institution has been desperately suppressing this nightmarish discovery because it proves that the ruling elite are direct descendants of the alien overseers — and they STILL view ordinary humans as their property. This diabolical bloodline maintains its repulsive control through banking, media, and political systems.",
            "The evil Anunnaki never left — they went underground and continue to manipulate human civilization from their appalling subterranean strongholds. SHARE THIS IMMEDIATELY! The horrifying truth about our enslaved origins must reach every person on Earth before the monstrous overlords activate their devastating final control protocol!",
        ],
    },
    {
        "id": "CW-C13",
        "category": "C",
        "expected": (0, 30),
        "title": "ALERT: Your Smart TV Is Watching You — Hidden Cameras Found In Every Screen",
        "url": "https://truth-awakening-news.net/smart-tv-hidden-cameras",
        "paragraphs": [
            "The most TERRIFYING surveillance revelation ever uncovered: every smart TV manufactured in the last decade contains a hidden camera secretly recording everything that happens in your living room. The horrifying footage is transmitted to government data centers where it is analyzed by artificial intelligence systems designed to monitor and control your behavior.",
            "Courageous hardware engineers who disassembled popular TV models discovered the sickening truth — microscopic cameras disguised as infrared sensors are embedded behind the screen glass, invisible to the naked eye. These monstrous devices can see in complete darkness and record with devastating clarity.",
            "The diabolical 'Project Living Room' captures intimate moments, private conversations, and behavioral patterns of millions of unsuspecting families. The evil intelligence agencies behind this repulsive program have created the most comprehensive and nightmarish domestic surveillance network in human history.",
            "Your most private moments are being watched, recorded, and analyzed by faceless bureaucrats in underground facilities. This appalling violation of every person's fundamental right to privacy is the most horrifying betrayal of trust ever perpetrated by any government!",
            "COVER YOUR TV SCREEN WITH OPAQUE TAPE IMMEDIATELY! The monstrous surveillance state has turned your own home into a prison. Share this devastating truth before they silence everyone who dares expose this abominable and catastrophic attack on human freedom!",
        ],
    },
    {
        "id": "CW-C14",
        "category": "C",
        "expected": (0, 30),
        "title": "BOMBSHELL: Central Banks Secretly Planning To Replace All Cash With Trackable Digital Currency",
        "url": "https://truth-awakening-news.net/central-banks-digital-currency-control",
        "paragraphs": [
            "The most DEVASTATING financial conspiracy in history is about to be unleashed: central banks worldwide are secretly preparing to abolish all physical cash and replace it with a nightmarish digital currency that tracks every single purchase you make. This terrifying system will give the evil globalist elite total control over your money and your life.",
            "Leaked documents from the Bank for International Settlements reveal the sickening 'Project Panopticon' — a horrifying plan to implement programmable money that can be remotely frozen, confiscated, or expired by government bureaucrats. The monstrous system will allow them to punish anyone who dares to dissent by cutting off their ability to buy food.",
            "The diabolical central bank digital currency will include a devastating social credit system that monitors your purchases and assigns behavior scores. Buy too much meat? Your account is frozen. Post something the government doesn't like? Your savings are confiscated. This appalling tyranny makes communist China look like a beacon of freedom.",
            "WITHDRAW YOUR CASH NOW before they implement this monstrous system! The evil forces behind this repulsive financial enslavement scheme are moving faster than anyone realizes. Once physical money is abolished, there will be NO escape from their horrifying surveillance state!",
            "This catastrophic threat to human freedom must be stopped! The abominable bankers orchestrating this nightmarish plot will control every aspect of your existence through your wallet. SHARE THIS IMMEDIATELY — your financial freedom and survival depend on it!",
        ],
    },
    {
        "id": "CW-C15",
        "category": "C",
        "expected": (0, 30),
        "title": "TERRIFYING: Scientists Creating Human-Animal Hybrids In Secret Underground Labs",
        "url": "https://truth-awakening-news.net/human-animal-hybrids-labs",
        "paragraphs": [
            "The most HORRIFYING genetic experiments in human history are being conducted in secret underground laboratories funded by billionaire eugenicists. Rogue scientists are creating monstrous human-animal hybrid creatures — chimeras with human intelligence and animal features — in a sickening violation of every natural and moral law.",
            "Brave whistleblowers who escaped these nightmarish facilities describe terrifying scenes: rows of tanks containing partially-developed hybrid beings, some with human faces on animal bodies, others with devastating mutations that cause them to scream in constant agony. The repulsive scientists show no remorse for their diabolical creations.",
            "The evil purpose behind this abominable program is to create a race of expendable super-soldiers and organ farms for the global elite. The horrifying creatures are engineered to be stronger and more obedient than natural humans, designed to replace us as the dominant species on Earth.",
            "Every major biotech corporation is secretly involved in this monstrous conspiracy, hiding their appalling research behind legitimate pharmaceutical operations. The devastating implications for humanity cannot be overstated — we are being replaced by our own nightmarish creations!",
            "DEMAND AN IMMEDIATE BAN on all genetic research! The sickening scientists playing God in their underground horror chambers must be stopped before their catastrophic abominations escape and destroy civilization as we know it!",
        ],
    },
    {
        "id": "CW-C16",
        "category": "C",
        "expected": (0, 30),
        "title": "SHOCKING: Grocery Store Barcodes Contain Hidden Mind-Altering Frequencies When Scanned",
        "url": "https://truth-awakening-news.net/barcodes-mind-altering-frequencies",
        "paragraphs": [
            "A DEVASTATING discovery by independent researchers has exposed the most sickening mass-manipulation tool ever created: the barcodes on every product in your grocery store emit horrifying mind-altering frequencies when scanned at checkout. These terrifying sound waves, inaudible to the conscious mind, implant subliminal commands that control your purchasing behavior and political beliefs.",
            "The monstrous 'Barcode Frequency Protocol' was developed by a secret consortium of intelligence agencies and multinational corporations to create the ultimate consumer control system. Every beep at the checkout is actually a nightmarish neural programming signal that bypasses your conscious defenses and rewrites your brain's decision-making pathways.",
            "The evil architects of this diabolical system have been refining the technology for over three decades, gradually increasing the devastating mind-control frequencies with each new barcode standard. The horrifying result is a population of obedient consumers who buy what they're told and think what they're programmed to think.",
            "COVER YOUR EARS AT EVERY CHECKOUT! The appalling corporations behind this repulsive conspiracy are literally rewiring your brain with every grocery purchase. This monstrous assault on human free will is the most catastrophic and abominable crime against consciousness ever perpetrated!",
            "Share this terrifying truth with EVERYONE! The evil forces controlling the barcode system will stop at nothing to maintain their sickening grip on humanity's collective mind. Only by exposing this nightmarish conspiracy can we hope to break free from their devastating mental enslavement!",
        ],
    },
]
