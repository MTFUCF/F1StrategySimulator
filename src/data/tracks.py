"""F1 circuit data for the strategy simulator.

Each track includes real-world race parameters: lap count, base lap time,
typical track temperature, pit lane time loss, circuit length, and layout
coordinates for the animated track map.

Track map coordinates are normalized to a 0-1000 viewBox and represent
a simplified outline of the circuit for SVG rendering.
"""

from src.models.schemas import TrackInfo

# Simplified track outline coordinates (x, y) normalized to a 0-1000 viewBox.
# Each set of points traces the real-world circuit layout so that, when
# rendered with quadratic Bézier smoothing, it produces a recognisable
# silhouette of the actual track.  Coordinates are listed in driving
# order (clockwise or counter-clockwise as per the real direction of
# travel) starting near the start/finish line.
TRACK_MAPS: dict[str, list[tuple[int, int]]] = {
    # Bahrain International Circuit — complex infield with T5-T7 jut to the
    # right and a long main straight on the west side.
    "bahrain": [
        (250, 830), (250, 500), (250, 250), (350, 200), (420, 240),
        (450, 300), (550, 250), (650, 180), (750, 220), (730, 350),
        (650, 400), (580, 500), (550, 620), (500, 720), (420, 780),
        (350, 820),
    ],
    # Jeddah Corniche Circuit — very long and narrow street circuit along the
    # coast, running north then hairpinning back south.
    "jeddah": [
        (250, 900), (200, 750), (150, 600), (130, 450), (120, 300),
        (150, 200), (250, 140), (400, 100), (550, 110), (650, 150),
        (700, 250), (720, 400), (700, 550), (680, 680), (650, 780),
        (580, 850), (450, 890), (350, 900),
    ],
    # Albert Park Circuit — D-shaped lakeside circuit (Melbourne).
    "albert_park": [
        (350, 800), (200, 750), (130, 630), (120, 500), (130, 370),
        (200, 250), (300, 180), (450, 140), (600, 160), (700, 220),
        (760, 340), (780, 480), (760, 600), (700, 700), (600, 760),
        (480, 790),
    ],
    # Suzuka — distinctive figure-8 with an overpass crossover. Upper loop
    # covers the Esses/Dunlop, lower loop covers Spoon/130R/Casio.
    "suzuka": [
        (400, 450), (500, 400), (600, 350), (680, 280), (750, 220),
        (800, 280), (820, 380), (800, 460), (720, 520), (600, 560),
        (480, 620), (350, 680), (250, 700), (180, 650), (130, 560),
        (150, 460), (200, 380), (280, 350), (350, 400),
    ],
    # Shanghai International Circuit — signature spiral turns 1-3 on the
    # west side and a long back straight along the east.
    "shanghai": [
        (350, 800), (250, 700), (180, 580), (200, 450), (280, 380),
        (200, 300), (180, 200), (250, 130), (400, 100), (600, 110),
        (780, 140), (820, 250), (800, 400), (750, 530), (700, 640),
        (620, 730), (500, 780),
    ],
    # Miami International Autodrome — roughly rectangular layout around
    # Hard Rock Stadium with long north straight.
    "miami": [
        (300, 800), (200, 700), (150, 550), (180, 400), (250, 300),
        (400, 230), (600, 200), (750, 230), (800, 350), (780, 500),
        (800, 620), (750, 730), (630, 800), (500, 820), (400, 810),
    ],
    # Imola (Autodromo Enzo e Dino Ferrari) — roughly triangular with
    # Tamburello chicane at the east end and Rivazza at the south.
    "imola": [
        (200, 350), (400, 300), (600, 260), (750, 280), (800, 350),
        (780, 450), (750, 550), (700, 650), (600, 700), (450, 720),
        (300, 700), (180, 660), (150, 560), (180, 470), (200, 400),
    ],
    # Circuit de Monaco — tight harbour-hugging street circuit with the
    # famous Grand Hotel Hairpin, Tunnel, Swimming Pool, and Rascasse.
    "monaco": [
        (350, 750), (500, 700), (600, 600), (650, 480), (700, 350),
        (680, 250), (620, 200), (560, 250), (530, 350), (480, 420),
        (400, 500), (300, 580), (250, 650), (200, 720), (250, 780),
        (300, 760),
    ],
    # Circuit de Barcelona-Catalunya — boot-shaped layout with the long T5
    # right-hander going south.
    "barcelona": [
        (200, 600), (200, 400), (230, 250), (350, 180), (500, 150),
        (650, 200), (720, 320), (750, 480), (720, 600), (650, 700),
        (520, 750), (400, 720), (300, 680), (250, 650),
    ],
    # Circuit Gilles Villeneuve — narrow island circuit with two long
    # straights, the famous Wall of Champions, and the T10 hairpin.
    "montreal": [
        (180, 650), (280, 700), (400, 720), (600, 700), (720, 650),
        (800, 550), (780, 420), (750, 300), (700, 200), (620, 150),
        (540, 200), (500, 350), (450, 480), (380, 560), (300, 620),
        (230, 650),
    ],
    # Red Bull Ring — one of the shortest circuits, climbing uphill to T3
    # then sweeping back downhill.
    "spielberg": [
        (300, 800), (280, 600), (250, 420), (320, 300), (380, 200),
        (500, 160), (650, 200), (750, 320), (780, 480), (700, 620),
        (580, 720), (450, 780),
    ],
    # Silverstone Circuit — complex, arrow-like layout with the famous
    # Maggots-Becketts-Chapel S-curves, Copse, and Stowe.
    "silverstone": [
        (180, 500), (150, 380), (180, 280), (280, 200), (380, 160),
        (480, 200), (650, 180), (800, 220), (830, 330), (780, 420),
        (680, 490), (550, 530), (420, 560), (330, 620), (280, 700),
        (200, 650),
    ],
    # Hungaroring — tight, omega (Ω)-shaped circuit with the main straight
    # running downhill from north to south into T1.
    "hungaroring": [
        (500, 200), (520, 400), (550, 560), (480, 650), (380, 700),
        (280, 680), (200, 600), (180, 480), (200, 370), (280, 300),
        (350, 250), (430, 220), (480, 210),
    ],
    # Circuit de Spa-Francorchamps — large triangular layout with La Source
    # at the top-left, Eau Rouge/Raidillon, Kemmel Straight, and Pouhon.
    "spa": [
        (200, 200), (220, 320), (280, 360), (380, 280), (550, 200),
        (620, 250), (680, 350), (700, 480), (650, 600), (580, 680),
        (480, 740), (380, 780), (280, 750), (200, 650), (160, 500),
        (150, 350), (180, 260),
    ],
    # Circuit Zandvoort — compact coastal circuit with banked turns 3 and
    # 14 (Hugenholtz and the final banked hairpin).
    "zandvoort": [
        (300, 700), (200, 620), (160, 500), (180, 380), (280, 300),
        (420, 250), (580, 220), (720, 280), (780, 400), (760, 530),
        (680, 630), (550, 680), (420, 700),
    ],
    # Autodromo Nazionale Monza — Temple of Speed: elongated shape with
    # long straights, Curva Grande, Lesmo, Ascari, and Parabolica.
    "monza": [
        (300, 800), (280, 650), (260, 500), (300, 400), (450, 300),
        (600, 250), (700, 200), (780, 280), (800, 380), (780, 500),
        (700, 600), (650, 700), (550, 760), (420, 800),
    ],
    # Baku City Circuit — long, narrow L-shaped street circuit with a 2.2 km
    # waterfront straight and a tight castle section in the Old City.
    "baku": [
        (450, 850), (650, 830), (780, 780), (800, 600), (790, 400),
        (780, 250), (720, 180), (600, 150), (480, 180), (380, 220),
        (300, 350), (280, 500), (300, 650), (350, 780), (400, 840),
    ],
    # Marina Bay Street Circuit — complex street circuit around the bay
    # with many right-angle turns and the Singapore Flyer backDrop.
    "singapore": [
        (350, 800), (250, 720), (200, 600), (180, 450), (200, 320),
        (300, 230), (450, 200), (620, 220), (750, 280), (800, 400),
        (780, 550), (750, 680), (680, 760), (550, 800), (450, 810),
    ],
    # Circuit of the Americas — multi-sector layout with the dramatic uphill
    # blind T1, Maggots-Becketts-inspired S-curves, and a stadium section.
    "cota": [
        (200, 650), (200, 500), (230, 350), (320, 280), (400, 230),
        (480, 280), (560, 230), (640, 280), (750, 300), (850, 350),
        (830, 450), (750, 550), (650, 650), (550, 720), (420, 750),
        (300, 720),
    ],
    # Autódromo Hermanos Rodríguez — features the iconic Foro Sol Stadium
    # Section, the Peraltada, and long main straight.
    "mexico_city": [
        (350, 650), (500, 630), (650, 600), (720, 500), (700, 380),
        (650, 280), (550, 220), (400, 200), (280, 250), (200, 370),
        (180, 500), (200, 620), (250, 700), (350, 720),
    ],
    # Interlagos (Autódromo José Carlos Pace) — compact counter-clockwise
    # boomerang shape with the Senna S at turn 1-2 and uphill return.
    "interlagos": [
        (250, 250), (450, 220), (650, 250), (720, 350), (750, 480),
        (700, 600), (600, 700), (450, 750), (300, 730), (200, 660),
        (150, 530), (170, 400), (210, 310),
    ],
    # Las Vegas Strip Circuit — extremely elongated with the famous 1.2-mile
    # Strip straight across the top and tight corners at either end.
    "las_vegas": [
        (750, 750), (750, 600), (780, 450), (750, 300), (700, 200),
        (600, 150), (400, 130), (200, 150), (120, 220), (150, 350),
        (200, 480), (300, 580), (450, 650), (600, 700), (700, 740),
    ],
    # Losail International Circuit — flowing motorcycle-origin layout with
    # sweeping corners and a long main straight.
    "losail": [
        (200, 700), (200, 500), (220, 350), (320, 250), (450, 200),
        (600, 220), (720, 280), (780, 400), (760, 530), (700, 630),
        (600, 700), (450, 740), (300, 730),
    ],
    # Yas Marina Circuit — modern layout with the Yas Hotel bridge, two
    # main straights, and a marina section.
    "yas_marina": [
        (200, 600), (200, 420), (230, 280), (350, 200), (500, 180),
        (650, 200), (730, 300), (780, 430), (750, 560), (700, 650),
        (580, 720), (430, 750), (300, 720), (230, 670),
    ],
}


TRACKS: dict[str, TrackInfo] = {
    "bahrain": TrackInfo(
        id="bahrain", name="Bahrain International Circuit",
        country="Bahrain", city="Sakhir",
        total_laps=57, base_lap_time=93.0, track_temperature=42.0,
        pit_stop_time_loss=22.5, track_length_km=5.412, num_turns=15,
        drs_zones=3, track_type="permanent",
    ),
    "jeddah": TrackInfo(
        id="jeddah", name="Jeddah Corniche Circuit",
        country="Saudi Arabia", city="Jeddah",
        total_laps=50, base_lap_time=90.5, track_temperature=38.0,
        pit_stop_time_loss=23.0, track_length_km=6.174, num_turns=27,
        drs_zones=3, track_type="street",
    ),
    "albert_park": TrackInfo(
        id="albert_park", name="Albert Park Circuit",
        country="Australia", city="Melbourne",
        total_laps=58, base_lap_time=80.0, track_temperature=32.0,
        pit_stop_time_loss=22.0, track_length_km=5.278, num_turns=14,
        drs_zones=4, track_type="street",
    ),
    "suzuka": TrackInfo(
        id="suzuka", name="Suzuka International Racing Course",
        country="Japan", city="Suzuka",
        total_laps=53, base_lap_time=92.0, track_temperature=30.0,
        pit_stop_time_loss=22.0, track_length_km=5.807, num_turns=18,
        drs_zones=2, track_type="permanent",
    ),
    "shanghai": TrackInfo(
        id="shanghai", name="Shanghai International Circuit",
        country="China", city="Shanghai",
        total_laps=56, base_lap_time=96.0, track_temperature=28.0,
        pit_stop_time_loss=23.0, track_length_km=5.451, num_turns=16,
        drs_zones=2, track_type="permanent",
    ),
    "miami": TrackInfo(
        id="miami", name="Miami International Autodrome",
        country="United States", city="Miami",
        total_laps=57, base_lap_time=91.5, track_temperature=45.0,
        pit_stop_time_loss=22.5, track_length_km=5.412, num_turns=19,
        drs_zones=3, track_type="street",
    ),
    "imola": TrackInfo(
        id="imola", name="Autodromo Enzo e Dino Ferrari",
        country="Italy", city="Imola",
        total_laps=63, base_lap_time=78.0, track_temperature=35.0,
        pit_stop_time_loss=22.0, track_length_km=4.909, num_turns=19,
        drs_zones=2, track_type="permanent",
    ),
    "monaco": TrackInfo(
        id="monaco", name="Circuit de Monaco",
        country="Monaco", city="Monte Carlo",
        total_laps=78, base_lap_time=75.0, track_temperature=34.0,
        pit_stop_time_loss=24.0, track_length_km=3.337, num_turns=19,
        drs_zones=1, track_type="street",
    ),
    "barcelona": TrackInfo(
        id="barcelona", name="Circuit de Barcelona-Catalunya",
        country="Spain", city="Barcelona",
        total_laps=66, base_lap_time=79.0, track_temperature=40.0,
        pit_stop_time_loss=22.0, track_length_km=4.657, num_turns=14,
        drs_zones=2, track_type="permanent",
    ),
    "montreal": TrackInfo(
        id="montreal", name="Circuit Gilles Villeneuve",
        country="Canada", city="Montreal",
        total_laps=70, base_lap_time=76.0, track_temperature=33.0,
        pit_stop_time_loss=22.0, track_length_km=4.361, num_turns=14,
        drs_zones=2, track_type="street",
    ),
    "spielberg": TrackInfo(
        id="spielberg", name="Red Bull Ring",
        country="Austria", city="Spielberg",
        total_laps=71, base_lap_time=67.0, track_temperature=35.0,
        pit_stop_time_loss=21.5, track_length_km=4.318, num_turns=10,
        drs_zones=3, track_type="permanent",
    ),
    "silverstone": TrackInfo(
        id="silverstone", name="Silverstone Circuit",
        country="United Kingdom", city="Silverstone",
        total_laps=52, base_lap_time=91.0, track_temperature=28.0,
        pit_stop_time_loss=22.0, track_length_km=5.891, num_turns=18,
        drs_zones=2, track_type="permanent",
    ),
    "hungaroring": TrackInfo(
        id="hungaroring", name="Hungaroring",
        country="Hungary", city="Budapest",
        total_laps=70, base_lap_time=79.0, track_temperature=42.0,
        pit_stop_time_loss=22.5, track_length_km=4.381, num_turns=14,
        drs_zones=2, track_type="permanent",
    ),
    "spa": TrackInfo(
        id="spa", name="Circuit de Spa-Francorchamps",
        country="Belgium", city="Stavelot",
        total_laps=44, base_lap_time=107.0, track_temperature=26.0,
        pit_stop_time_loss=23.0, track_length_km=7.004, num_turns=19,
        drs_zones=2, track_type="permanent",
    ),
    "zandvoort": TrackInfo(
        id="zandvoort", name="Circuit Zandvoort",
        country="Netherlands", city="Zandvoort",
        total_laps=72, base_lap_time=73.0, track_temperature=27.0,
        pit_stop_time_loss=21.5, track_length_km=4.259, num_turns=14,
        drs_zones=2, track_type="permanent",
    ),
    "monza": TrackInfo(
        id="monza", name="Autodromo Nazionale Monza",
        country="Italy", city="Monza",
        total_laps=53, base_lap_time=82.0, track_temperature=36.0,
        pit_stop_time_loss=23.0, track_length_km=5.793, num_turns=11,
        drs_zones=2, track_type="permanent",
    ),
    "baku": TrackInfo(
        id="baku", name="Baku City Circuit",
        country="Azerbaijan", city="Baku",
        total_laps=51, base_lap_time=103.0, track_temperature=40.0,
        pit_stop_time_loss=24.0, track_length_km=6.003, num_turns=20,
        drs_zones=2, track_type="street",
    ),
    "singapore": TrackInfo(
        id="singapore", name="Marina Bay Street Circuit",
        country="Singapore", city="Singapore",
        total_laps=62, base_lap_time=99.0, track_temperature=38.0,
        pit_stop_time_loss=24.0, track_length_km=4.940, num_turns=19,
        drs_zones=3, track_type="street",
    ),
    "cota": TrackInfo(
        id="cota", name="Circuit of the Americas",
        country="United States", city="Austin",
        total_laps=56, base_lap_time=97.0, track_temperature=38.0,
        pit_stop_time_loss=22.5, track_length_km=5.513, num_turns=20,
        drs_zones=2, track_type="permanent",
    ),
    "mexico_city": TrackInfo(
        id="mexico_city", name="Autódromo Hermanos Rodríguez",
        country="Mexico", city="Mexico City",
        total_laps=71, base_lap_time=79.0, track_temperature=42.0,
        pit_stop_time_loss=22.0, track_length_km=4.304, num_turns=17,
        drs_zones=3, track_type="permanent",
    ),
    "interlagos": TrackInfo(
        id="interlagos", name="Autódromo José Carlos Pace",
        country="Brazil", city="São Paulo",
        total_laps=71, base_lap_time=73.0, track_temperature=37.0,
        pit_stop_time_loss=22.0, track_length_km=4.309, num_turns=15,
        drs_zones=2, track_type="permanent",
    ),
    "las_vegas": TrackInfo(
        id="las_vegas", name="Las Vegas Strip Circuit",
        country="United States", city="Las Vegas",
        total_laps=50, base_lap_time=95.0, track_temperature=20.0,
        pit_stop_time_loss=23.5, track_length_km=6.201, num_turns=17,
        drs_zones=2, track_type="street",
    ),
    "losail": TrackInfo(
        id="losail", name="Losail International Circuit",
        country="Qatar", city="Lusail",
        total_laps=57, base_lap_time=87.0, track_temperature=38.0,
        pit_stop_time_loss=22.5, track_length_km=5.380, num_turns=16,
        drs_zones=2, track_type="permanent",
    ),
    "yas_marina": TrackInfo(
        id="yas_marina", name="Yas Marina Circuit",
        country="United Arab Emirates", city="Abu Dhabi",
        total_laps=58, base_lap_time=87.0, track_temperature=36.0,
        pit_stop_time_loss=22.5, track_length_km=5.281, num_turns=16,
        drs_zones=2, track_type="permanent",
    ),
}


def get_all_tracks() -> list[TrackInfo]:
    """Return all available tracks sorted by country name."""
    return sorted(TRACKS.values(), key=lambda t: t.country)


def get_track(track_id: str) -> TrackInfo | None:
    """Look up a track by its unique identifier."""
    return TRACKS.get(track_id)


def get_track_map(track_id: str) -> list[tuple[int, int]] | None:
    """Return the SVG path coordinates for a track layout."""
    return TRACK_MAPS.get(track_id)
