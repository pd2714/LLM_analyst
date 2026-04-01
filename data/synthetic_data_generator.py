"""Generate a realistic synthetic scholarly publication dataset."""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import get_settings


TOPICS = [
    {"topic_name": "moire materials", "topic_category": "quantum materials", "field": "quantum materials", "trend": "post2018"},
    {"topic_name": "twisted bilayer graphene", "topic_category": "quantum materials", "field": "quantum materials", "trend": "breakthrough"},
    {"topic_name": "topological materials", "topic_category": "quantum materials", "field": "quantum materials", "trend": "steady"},
    {"topic_name": "condensed matter theory", "topic_category": "theory", "field": "condensed matter theory", "trend": "steady"},
    {"topic_name": "quantum computing", "topic_category": "quantum information", "field": "quantum computing", "trend": "post2018"},
    {"topic_name": "machine learning for science", "topic_category": "methods", "field": "machine learning for science", "trend": "post2020"},
    {"topic_name": "statistical physics", "topic_category": "theory", "field": "statistical physics", "trend": "legacy"},
    {"topic_name": "computational materials", "topic_category": "materials", "field": "computational materials", "trend": "post2018"},
    {"topic_name": "nonequilibrium dynamics", "topic_category": "theory", "field": "nonequilibrium dynamics", "trend": "steady"},
    {"topic_name": "superconductivity", "topic_category": "quantum materials", "field": "quantum materials", "trend": "legacy"},
    {"topic_name": "quantum error correction", "topic_category": "quantum information", "field": "quantum computing", "trend": "post2020"},
    {"topic_name": "quantum sensing", "topic_category": "quantum information", "field": "quantum computing", "trend": "post2018"},
    {"topic_name": "spintronics", "topic_category": "materials", "field": "materials science", "trend": "steady"},
    {"topic_name": "2D materials", "topic_category": "materials", "field": "materials science", "trend": "steady"},
    {"topic_name": "neuromorphic materials", "topic_category": "materials", "field": "materials science", "trend": "post2020"},
    {"topic_name": "foundation models for science", "topic_category": "methods", "field": "machine learning for science", "trend": "post2020"},
    {"topic_name": "inverse materials design", "topic_category": "methods", "field": "computational materials", "trend": "post2020"},
    {"topic_name": "high-throughput screening", "topic_category": "methods", "field": "computational materials", "trend": "post2018"},
    {"topic_name": "correlated electron systems", "topic_category": "quantum materials", "field": "condensed matter theory", "trend": "steady"},
    {"topic_name": "many-body localization", "topic_category": "theory", "field": "nonequilibrium dynamics", "trend": "steady"},
    {"topic_name": "tensor networks", "topic_category": "methods", "field": "condensed matter theory", "trend": "steady"},
    {"topic_name": "autonomous laboratories", "topic_category": "methods", "field": "machine learning for science", "trend": "post2020"},
    {"topic_name": "quantum simulation", "topic_category": "quantum information", "field": "quantum computing", "trend": "post2018"},
    {"topic_name": "electronic structure methods", "topic_category": "methods", "field": "computational materials", "trend": "steady"},
]

FIELDS = sorted({topic["field"] for topic in TOPICS} | {"materials science"})

INSTITUTIONS = [
    {"institution": "MIT", "country": "USA", "bias_fields": ["quantum computing", "machine learning for science", "materials science"]},
    {"institution": "Stanford University", "country": "USA", "bias_fields": ["machine learning for science", "materials science"]},
    {"institution": "Harvard University", "country": "USA", "bias_fields": ["quantum materials", "condensed matter theory"]},
    {"institution": "University of California Berkeley", "country": "USA", "bias_fields": ["quantum computing", "computational materials"]},
    {"institution": "Caltech", "country": "USA", "bias_fields": ["condensed matter theory", "nonequilibrium dynamics"]},
    {"institution": "Princeton University", "country": "USA", "bias_fields": ["topological materials", "statistical physics"]},
    {"institution": "University of Chicago", "country": "USA", "bias_fields": ["quantum materials", "quantum computing"]},
    {"institution": "University of Toronto", "country": "Canada", "bias_fields": ["machine learning for science", "statistical physics"]},
    {"institution": "University of British Columbia", "country": "Canada", "bias_fields": ["materials science", "computational materials"]},
    {"institution": "University of Oxford", "country": "UK", "bias_fields": ["quantum computing", "materials science"]},
    {"institution": "University of Cambridge", "country": "UK", "bias_fields": ["condensed matter theory", "quantum materials"]},
    {"institution": "Imperial College London", "country": "UK", "bias_fields": ["computational materials", "machine learning for science"]},
    {"institution": "ETH Zurich", "country": "Switzerland", "bias_fields": ["quantum materials", "computational materials"]},
    {"institution": "EPFL", "country": "Switzerland", "bias_fields": ["machine learning for science", "2D materials"]},
    {"institution": "Max Planck Institute for Solid State Research", "country": "Germany", "bias_fields": ["quantum materials", "superconductivity"]},
    {"institution": "Technical University of Munich", "country": "Germany", "bias_fields": ["computational materials", "quantum computing"]},
    {"institution": "University of Tokyo", "country": "Japan", "bias_fields": ["materials science", "spintronics"]},
    {"institution": "Kyoto University", "country": "Japan", "bias_fields": ["condensed matter theory", "superconductivity"]},
    {"institution": "Seoul National University", "country": "South Korea", "bias_fields": ["2D materials", "materials science"]},
    {"institution": "KAIST", "country": "South Korea", "bias_fields": ["quantum computing", "machine learning for science"]},
    {"institution": "Tsinghua University", "country": "China", "bias_fields": ["materials science", "quantum materials"]},
    {"institution": "Peking University", "country": "China", "bias_fields": ["condensed matter theory", "topological materials"]},
    {"institution": "Shanghai Jiao Tong University", "country": "China", "bias_fields": ["computational materials", "machine learning for science"]},
    {"institution": "National University of Singapore", "country": "Singapore", "bias_fields": ["quantum computing", "materials science"]},
    {"institution": "A*STAR", "country": "Singapore", "bias_fields": ["autonomous laboratories", "inverse materials design"]},
    {"institution": "University of Melbourne", "country": "Australia", "bias_fields": ["statistical physics", "nonequilibrium dynamics"]},
    {"institution": "Australian National University", "country": "Australia", "bias_fields": ["quantum computing", "quantum sensing"]},
    {"institution": "Indian Institute of Science", "country": "India", "bias_fields": ["materials science", "computational materials"]},
    {"institution": "Indian Institute of Technology Bombay", "country": "India", "bias_fields": ["machine learning for science", "statistical physics"]},
    {"institution": "CNRS Paris", "country": "France", "bias_fields": ["quantum materials", "condensed matter theory"]},
    {"institution": "Sorbonne University", "country": "France", "bias_fields": ["nonequilibrium dynamics", "materials science"]},
    {"institution": "Delft University of Technology", "country": "Netherlands", "bias_fields": ["quantum computing", "topological materials"]},
    {"institution": "University of Copenhagen", "country": "Denmark", "bias_fields": ["quantum materials", "statistical physics"]},
    {"institution": "KTH Royal Institute of Technology", "country": "Sweden", "bias_fields": ["computational materials", "2D materials"]},
    {"institution": "University of Barcelona", "country": "Spain", "bias_fields": ["condensed matter theory", "superconductivity"]},
    {"institution": "University of São Paulo", "country": "Brazil", "bias_fields": ["statistical physics", "materials science"]},
]

COUNTRY_BONUS = {
    "USA": 1.25,
    "China": 1.15,
    "UK": 1.05,
    "Germany": 1.05,
    "Japan": 1.02,
}

PUBLISHERS = [
    "Nature Portfolio",
    "Elsevier",
    "Springer Nature",
    "APS",
    "IEEE",
    "ACM",
    "IOP Publishing",
    "Wiley",
]

FIRST_NAMES = [
    "Avery", "Mina", "Wei", "Priya", "Lucas", "Elena", "Noah", "Yuna", "Mateo", "Hannah",
    "Sofia", "Kai", "Arjun", "Camila", "Lena", "Jun", "Olivia", "Daniel", "Ananya", "Sara",
    "Hiro", "Isabella", "Ravi", "Emma", "Maya", "Ethan", "Aisha", "Luca", "Zoe", "Nina",
    "Leo", "Grace", "Yusuf", "Iris", "Owen", "Chloe", "Mila", "David", "Ari", "Nora",
]

LAST_NAMES = [
    "Kim", "Smith", "Wang", "Patel", "Garcia", "Chen", "Johnson", "Lee", "Kumar", "Tanaka",
    "Martinez", "Anderson", "Singh", "Brown", "Lopez", "Wilson", "Martin", "Thomas", "Moore", "Clark",
    "Hall", "Allen", "Young", "Hernandez", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill",
    "Flores", "Green", "Adams", "Baker", "Nelson", "Carter", "Mitchell", "Perez", "Roberts", "Turner",
]


@dataclass
class GeneratorConfig:
    num_researchers: int = 1800
    total_papers: int = 9200
    seed: int = 42


def trend_multiplier(trend: str, year: int) -> float:
    """Model topic growth or decline over time."""
    if trend == "legacy":
        return 1.25 if year <= 2015 else max(0.72, 1.15 - 0.05 * (year - 2015))
    if trend == "steady":
        return 1.0 + 0.015 * max(year - 2010, 0)
    if trend == "post2018":
        return 0.55 if year < 2018 else 1.0 + 0.18 * (year - 2018)
    if trend == "post2020":
        return 0.35 if year < 2020 else 1.0 + 0.28 * (year - 2020)
    if trend == "breakthrough":
        return 0.2 if year < 2018 else 1.4 + 0.35 * (year - 2018)
    return 1.0


def make_topics_df() -> pd.DataFrame:
    records = []
    for topic_id, topic in enumerate(TOPICS, start=1):
        records.append(
            {
                "topic_id": topic_id,
                "topic_name": topic["topic_name"],
                "topic_category": topic["topic_category"],
            }
        )
    return pd.DataFrame(records)


def make_venues_df(rng: np.random.Generator) -> tuple[pd.DataFrame, dict[int, float]]:
    """Create realistic venues with different prestige levels."""
    field_templates = {
        "quantum materials": [
            ("Journal of Quantum Materials", "journal", 1.35),
            ("Advanced Quantum Matter", "journal", 1.25),
            ("Quantum Materials Letters", "journal", 1.05),
            ("International Symposium on Quantum Materials", "conference", 0.95),
            ("Workshop on Emergent Quantum Phases", "workshop", 0.85),
        ],
        "condensed matter theory": [
            ("Condensed Matter Theory Review", "journal", 1.2),
            ("Journal of Many-Body Physics", "journal", 1.12),
            ("Theory of Complex Materials", "journal", 1.0),
            ("Conference on Theoretical Condensed Matter", "conference", 0.92),
            ("School on Tensor and Many-Body Methods", "workshop", 0.8),
        ],
        "quantum computing": [
            ("Quantum Computing Systems", "journal", 1.3),
            ("Transactions on Quantum Information", "journal", 1.18),
            ("International Conference on Quantum Computing", "conference", 1.1),
            ("Workshop on Quantum Algorithms", "workshop", 0.9),
            ("Quantum Error Correction Summit", "conference", 1.0),
        ],
        "machine learning for science": [
            ("Machine Learning for Science", "journal", 1.28),
            ("Computational Discovery Letters", "journal", 1.1),
            ("Conference on AI for Scientific Discovery", "conference", 1.16),
            ("Workshop on Scientific Foundation Models", "workshop", 0.96),
            ("Autonomous Research Systems Forum", "conference", 1.02),
        ],
        "statistical physics": [
            ("Statistical Physics Reports", "journal", 1.14),
            ("Journal of Complex Statistical Systems", "journal", 1.0),
            ("Conference on Statistical Mechanics", "conference", 0.9),
            ("Nonequilibrium and Fluctuations Workshop", "workshop", 0.82),
        ],
        "computational materials": [
            ("Computational Materials Science Frontiers", "journal", 1.22),
            ("Electronic Structure Communications", "journal", 1.08),
            ("Conference on Computational Materials", "conference", 0.98),
            ("Inverse Design Workshop", "workshop", 0.88),
            ("High-Throughput Materials Summit", "conference", 1.02),
        ],
        "nonequilibrium dynamics": [
            ("Nonequilibrium Dynamics Journal", "journal", 1.1),
            ("Dynamics in Complex Matter", "journal", 0.98),
            ("Conference on Driven Quantum Systems", "conference", 0.92),
            ("Workshop on Relaxation and Thermalization", "workshop", 0.8),
        ],
        "materials science": [
            ("Advanced Materials Systems", "journal", 1.24),
            ("Journal of Functional Materials", "journal", 1.02),
            ("Materials Discovery Conference", "conference", 0.96),
            ("2D and Neuromorphic Materials Workshop", "workshop", 0.84),
        ],
    }

    records = []
    prestige_map: dict[int, float] = {}
    venue_id = 1
    for field, templates in field_templates.items():
        for venue_name, venue_type, prestige in templates:
            records.append(
                {
                    "venue_id": venue_id,
                    "venue_name": venue_name,
                    "venue_type": venue_type,
                    "publisher": rng.choice(PUBLISHERS),
                    "field": field,
                }
            )
            prestige_map[venue_id] = prestige
            venue_id += 1
    return pd.DataFrame(records), prestige_map


def choose_institution(field: str, rng: np.random.Generator) -> dict[str, str]:
    """Pick an institution with field-aware weighting."""
    weights = []
    for institution in INSTITUTIONS:
        weight = 1.0
        if field in institution["bias_fields"]:
            weight *= 2.4
        weight *= COUNTRY_BONUS.get(institution["country"], 1.0)
        weights.append(weight)
    probabilities = np.array(weights, dtype=float)
    probabilities /= probabilities.sum()
    index = rng.choice(len(INSTITUTIONS), p=probabilities)
    return INSTITUTIONS[index]


def make_researchers_df(config: GeneratorConfig, rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Create researchers and internal researcher profiles."""
    field_weights = np.array([1.0, 1.05, 1.08, 1.15, 1.1, 1.02, 0.98, 1.0], dtype=float)
    field_weights /= field_weights.sum()
    field_choices = [
        "condensed matter theory",
        "computational materials",
        "machine learning for science",
        "materials science",
        "nonequilibrium dynamics",
        "quantum computing",
        "quantum materials",
        "statistical physics",
    ]

    names_seen: dict[str, int] = {}
    records = []
    profiles = []

    for researcher_id in range(1, config.num_researchers + 1):
        field = rng.choice(field_choices, p=field_weights)
        institution_row = choose_institution(field, rng)

        full_name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        names_seen[full_name] = names_seen.get(full_name, 0) + 1
        if names_seen[full_name] > 1:
            full_name = f"{full_name} {names_seen[full_name]}"

        career_start_year = int(rng.integers(1996, 2025))
        productivity_tier = rng.choice(
            ["elite", "high", "medium", "light"],
            p=[0.05, 0.18, 0.47, 0.30],
        )
        productivity_score = {
            "elite": rng.uniform(2.6, 3.5),
            "high": rng.uniform(1.7, 2.5),
            "medium": rng.uniform(0.9, 1.6),
            "light": rng.uniform(0.35, 0.8),
        }[productivity_tier]
        influence_score = {
            "elite": rng.uniform(1.6, 2.3),
            "high": rng.uniform(1.2, 1.7),
            "medium": rng.uniform(0.85, 1.2),
            "light": rng.uniform(0.6, 0.95),
        }[productivity_tier]
        collaboration_style = rng.choice(["local", "regional", "global"], p=[0.46, 0.34, 0.20])

        records.append(
            {
                "researcher_id": researcher_id,
                "full_name": full_name,
                "institution": institution_row["institution"],
                "country": institution_row["country"],
                "primary_field": field,
                "career_start_year": career_start_year,
            }
        )
        profiles.append(
            {
                "researcher_id": researcher_id,
                "productivity_score": productivity_score,
                "influence_score": influence_score,
                "collaboration_style": collaboration_style,
            }
        )

    return pd.DataFrame(records), pd.DataFrame(profiles)


def build_yearly_paper_targets(total_papers: int) -> dict[int, int]:
    """Allocate paper counts across years with gradual growth."""
    years = list(range(2010, 2026))
    baseline = np.array([320 + 34 * (year - 2010) for year in years], dtype=float)
    scaled = baseline / baseline.sum() * total_papers
    counts = np.floor(scaled).astype(int)
    remainder = total_papers - counts.sum()
    for index in range(remainder):
        counts[index % len(counts)] += 1
    return dict(zip(years, counts))


def select_topic(year: int, rng: np.random.Generator) -> dict[str, str]:
    """Pick a topic with time-aware popularity."""
    weights = np.array([trend_multiplier(topic["trend"], year) for topic in TOPICS], dtype=float)
    weights /= weights.sum()
    return TOPICS[int(rng.choice(len(TOPICS), p=weights))]


def author_count_distribution(rng: np.random.Generator) -> int:
    """Sample multi-author paper sizes."""
    choices = np.array([1, 2, 3, 4, 5, 6, 7], dtype=int)
    probabilities = np.array([0.05, 0.16, 0.24, 0.22, 0.17, 0.10, 0.06], dtype=float)
    return int(rng.choice(choices, p=probabilities))


def paper_type_for_venue(venue_type: str, rng: np.random.Generator) -> str:
    if venue_type == "journal":
        return rng.choice(["research article", "review", "letter"], p=[0.76, 0.08, 0.16])
    if venue_type == "conference":
        return rng.choice(["conference paper", "research article"], p=[0.88, 0.12])
    return rng.choice(["workshop paper", "position paper"], p=[0.82, 0.18])


def make_title(topic: str, field: str, rng: np.random.Generator) -> str:
    openers = [
        "Scaling",
        "Learning",
        "Controlling",
        "Emergent",
        "Probing",
        "Designing",
        "Characterizing",
        "Robust",
        "Efficient",
        "Data-driven",
    ]
    nouns = [
        "correlations",
        "phases",
        "transport",
        "representations",
        "excitations",
        "workflows",
        "architectures",
        "screening strategies",
        "dynamics",
        "responses",
    ]
    suffixes = [
        f"in {topic}",
        f"for {topic}",
        f"using {topic}",
        f"with applications to {field}",
        f"across {topic} benchmarks",
    ]
    return f"{rng.choice(openers)} {rng.choice(nouns)} {rng.choice(suffixes)}"


def make_abstract(title: str, topic: str, field: str, year: int, rng: np.random.Generator) -> str:
    methods = [
        "first-principles simulations",
        "graph-based models",
        "many-body calculations",
        "benchmark experiments",
        "hybrid quantum-classical workflows",
        "high-throughput screening",
        "representation learning",
    ]
    outcomes = [
        "improve predictive accuracy",
        "reveal a robust trend",
        "identify new candidate systems",
        "clarify scaling behavior",
        "show strong agreement across baselines",
        "highlight a previously hidden regime",
    ]
    return (
        f"{title}. This {field} study uses {rng.choice(methods)} to analyze {topic} in data collected through the {year} publication cycle. "
        f"The resulting framework helps {rng.choice(outcomes)} while remaining grounded in realistic scholarly workflows."
    )


def citation_count(
    *,
    year: int,
    venue_prestige: float,
    topic_trend: str,
    lead_influence: float,
    rng: np.random.Generator,
) -> int:
    """Create a heavy-tailed citation distribution."""
    age = 2026 - year
    trend_factor = trend_multiplier(topic_trend, year)
    mean = 1.15 + 0.10 * age + 0.20 * venue_prestige + 0.14 * lead_influence + 0.05 * trend_factor
    sigma = 1.05
    base = rng.lognormal(mean=mean, sigma=sigma)
    adjusted = base * (1.0 + 0.08 * max(age - 3, 0))
    return int(min(4200, round(adjusted)))


def make_papers_and_links(
    *,
    config: GeneratorConfig,
    researchers_df: pd.DataFrame,
    researcher_profiles_df: pd.DataFrame,
    venues_df: pd.DataFrame,
    venue_prestige_map: dict[int, float],
    topics_df: pd.DataFrame,
    rng: np.random.Generator,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate papers plus bridge tables."""
    researchers = researchers_df.merge(researcher_profiles_df, on="researcher_id", how="inner")
    field_groups = {field: group.copy() for field, group in researchers.groupby("primary_field")}
    venue_groups = {field: group.copy() for field, group in venues_df.groupby("field")}
    topic_lookup = {row["topic_name"]: int(row["topic_id"]) for row in topics_df.to_dict(orient="records")}

    papers = []
    paper_authors = []
    paper_topics = []

    yearly_targets = build_yearly_paper_targets(config.total_papers)
    paper_id = 1

    for year, target_count in yearly_targets.items():
        for _ in range(target_count):
            topic = select_topic(year, rng)
            field = topic["field"]
            if field == "quantum materials":
                field_pool = field_groups.get("quantum materials")
            elif field in field_groups:
                field_pool = field_groups[field]
            else:
                field_pool = researchers

            eligible = field_pool[field_pool["career_start_year"] <= year]
            if eligible.empty:
                eligible = field_pool

            author_weights = eligible["productivity_score"].to_numpy(dtype=float)
            lead_row = eligible.iloc[int(rng.choice(len(eligible), p=author_weights / author_weights.sum()))]

            venue_pool = venue_groups.get(field)
            if venue_pool is None or venue_pool.empty:
                venue_pool = venues_df
            venue_weights = np.array(
                [venue_prestige_map[int(venue_id)] for venue_id in venue_pool["venue_id"]],
                dtype=float,
            )
            venue_row = venue_pool.iloc[int(rng.choice(len(venue_pool), p=venue_weights / venue_weights.sum()))]

            title = make_title(topic["topic_name"], field, rng)
            paper_type = paper_type_for_venue(str(venue_row["venue_type"]), rng)
            citations = citation_count(
                year=year,
                venue_prestige=venue_prestige_map[int(venue_row["venue_id"])],
                topic_trend=topic["trend"],
                lead_influence=float(lead_row["influence_score"]),
                rng=rng,
            )
            doi = f"10.4242/nlraa.{year}.{paper_id:05d}"
            abstract = make_abstract(title, topic["topic_name"], field, year, rng)

            papers.append(
                {
                    "paper_id": paper_id,
                    "title": title,
                    "publication_year": year,
                    "venue_id": int(venue_row["venue_id"]),
                    "paper_type": paper_type,
                    "citation_count": citations,
                    "doi": doi,
                    "abstract": abstract,
                    "topic_main": topic["topic_name"],
                }
            )

            author_count = author_count_distribution(rng)
            selected_authors = [int(lead_row["researcher_id"])]

            same_institution = eligible[
                (eligible["institution"] == lead_row["institution"])
                & (eligible["researcher_id"] != lead_row["researcher_id"])
            ]
            same_country = eligible[
                (eligible["country"] == lead_row["country"])
                & (~eligible["researcher_id"].isin(selected_authors))
            ]
            broad_field = eligible[~eligible["researcher_id"].isin(selected_authors)]
            cross_field = researchers[
                (researchers["career_start_year"] <= year)
                & (researchers["primary_field"] != lead_row["primary_field"])
                & (~researchers["researcher_id"].isin(selected_authors))
            ]

            pools = [same_institution, same_country, broad_field, cross_field]
            pool_probabilities = [0.42, 0.26, 0.24, 0.08]

            while len(selected_authors) < author_count:
                pool = pools[int(rng.choice(len(pools), p=pool_probabilities))]
                pool = pool[~pool["researcher_id"].isin(selected_authors)]
                if pool.empty:
                    pool = researchers[~researchers["researcher_id"].isin(selected_authors)]
                pool_weights = pool["productivity_score"].to_numpy(dtype=float)
                chosen = pool.iloc[int(rng.choice(len(pool), p=pool_weights / pool_weights.sum()))]
                selected_authors.append(int(chosen["researcher_id"]))

            corresponding_author_index = 0 if rng.random() < 0.75 else int(rng.integers(0, len(selected_authors)))
            for index, researcher_id in enumerate(selected_authors, start=1):
                paper_authors.append(
                    {
                        "paper_id": paper_id,
                        "researcher_id": researcher_id,
                        "author_position": index,
                        "is_corresponding": index - 1 == corresponding_author_index,
                    }
                )

            same_category_topics = [
                row for row in TOPICS
                if row["topic_category"] == topic["topic_category"] and row["topic_name"] != topic["topic_name"]
            ]
            secondary_count = int(rng.choice([1, 2], p=[0.64, 0.36]))
            selected_topic_names = [topic["topic_name"]]
            if same_category_topics:
                secondary_choices = rng.choice(
                    same_category_topics,
                    size=min(secondary_count, len(same_category_topics)),
                    replace=False,
                )
                for secondary in np.atleast_1d(secondary_choices):
                    selected_topic_names.append(str(secondary["topic_name"]))

            for topic_index, topic_name in enumerate(selected_topic_names):
                paper_topics.append(
                    {
                        "paper_id": paper_id,
                        "topic_id": topic_lookup[topic_name],
                        "relevance_score": round(float(rng.uniform(0.78, 0.98) if topic_index == 0 else rng.uniform(0.32, 0.76)), 3),
                    }
                )

            paper_id += 1

    return pd.DataFrame(papers), pd.DataFrame(paper_authors), pd.DataFrame(paper_topics)


def generate_synthetic_publication_data(config: GeneratorConfig | None = None) -> dict[str, pd.DataFrame]:
    """Generate all dataset tables as pandas DataFrames."""
    config = config or GeneratorConfig()
    rng = np.random.default_rng(config.seed)

    topics_df = make_topics_df()
    venues_df, venue_prestige_map = make_venues_df(rng)
    researchers_df, researcher_profiles_df = make_researchers_df(config, rng)
    papers_df, paper_authors_df, paper_topics_df = make_papers_and_links(
        config=config,
        researchers_df=researchers_df,
        researcher_profiles_df=researcher_profiles_df,
        venues_df=venues_df,
        venue_prestige_map=venue_prestige_map,
        topics_df=topics_df,
        rng=rng,
    )

    return {
        "researchers": researchers_df.sort_values("researcher_id").reset_index(drop=True),
        "venues": venues_df.sort_values("venue_id").reset_index(drop=True),
        "papers": papers_df.sort_values("paper_id").reset_index(drop=True),
        "paper_authors": paper_authors_df.sort_values(["paper_id", "author_position"]).reset_index(drop=True),
        "topics": topics_df.sort_values("topic_id").reset_index(drop=True),
        "paper_topics": paper_topics_df.sort_values(["paper_id", "topic_id"]).reset_index(drop=True),
    }


def save_dataset(dataset: dict[str, pd.DataFrame], output_dir: Path) -> None:
    """Write CSV files for manual inspection before database loading."""
    output_dir.mkdir(parents=True, exist_ok=True)
    for table_name, dataframe in dataset.items():
        dataframe.to_csv(output_dir / f"{table_name}.csv", index=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--researchers", type=int, default=1800, help="Number of researchers to generate.")
    parser.add_argument("--papers", type=int, default=9200, help="Number of papers to generate.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = get_settings()
    config = GeneratorConfig(
        num_researchers=args.researchers,
        total_papers=args.papers,
        seed=args.seed,
    )
    dataset = generate_synthetic_publication_data(config)
    save_dataset(dataset, settings.data_raw_dir)

    print("Synthetic dataset generated.")
    for table_name, dataframe in dataset.items():
        print(f"- {table_name}: {len(dataframe):,} rows -> {settings.data_raw_dir / f'{table_name}.csv'}")


if __name__ == "__main__":
    main()
