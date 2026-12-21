import pytest

import hpotk
from hpotk.constants.hpo.base import MODE_OF_INHERITANCE, PHENOTYPIC_ABNORMALITY
from hpotk.constants.hpo.frequency import (
    EXCLUDED,
    FREQUENT,
    OBLIGATE,
    OCCASIONAL,
    VERY_FREQUENT,
    VERY_RARE,
    HpoFrequency,
    parse_hpo_frequency,
)


class TestHpoBase:
    def test_phenotypic_abnormality(self):
        assert PHENOTYPIC_ABNORMALITY.value == "HP:0000118"

    def test_mode_of_inheritance(self):
        assert MODE_OF_INHERITANCE.value == "HP:0000005"


class TestHpoFrequency:
    def test_term_ids(self):
        assert EXCLUDED.value == "HP:0040285"
        assert VERY_RARE.value == "HP:0040284"
        assert OCCASIONAL.value == "HP:0040283"
        assert FREQUENT.value == "HP:0040282"
        assert VERY_FREQUENT.value == "HP:0040281"
        assert OBLIGATE.value == "HP:0040280"

    def test_explodes_on_non_freq_term(self):
        with pytest.raises(ValueError) as e:
            HpoFrequency(MODE_OF_INHERITANCE, 0.01, 0.04)
        assert e.value.args == ("Unknown frequency identifier",)

    @pytest.mark.parametrize(
        "term_id,frequency",
        [
            (EXCLUDED, 0.0),
            (VERY_RARE, 0.025),
            (OCCASIONAL, 0.16999999999),
            (FREQUENT, 0.545),
            (VERY_FREQUENT, 0.895),
            (OBLIGATE, 1.0),
        ],
    )
    def test_frequency(
        self,
        term_id: hpotk.TermId,
        frequency: float,
    ):
        hpo_frequency = parse_hpo_frequency(term_id)

        assert hpo_frequency is not None
        assert hpo_frequency.frequency == pytest.approx(frequency)

    @pytest.mark.parametrize(
        "term_id,cohort_size,expected",
        [
            # Cohort size 5
            (EXCLUDED, 5, 0),
            (VERY_RARE, 5, 1),
            (OCCASIONAL, 5, 1),
            (FREQUENT, 5, 3),
            (VERY_FREQUENT, 5, 4),
            (OBLIGATE, 5, 5),
            # Cohort size 10
            (EXCLUDED, 10, 0),
            (VERY_RARE, 10, 1),
            (OCCASIONAL, 10, 2),
            (FREQUENT, 10, 5),
            (VERY_FREQUENT, 10, 9),
            (OBLIGATE, 10, 10),
            # Cohort size 100
            (EXCLUDED, 100, 0),
            (VERY_RARE, 100, 2),
            (OCCASIONAL, 100, 17),
            (FREQUENT, 100, 55),
            (VERY_FREQUENT, 100, 90),
            (OBLIGATE, 100, 100),
        ],
    )
    def test_compute_numerator(
        self,
        term_id: hpotk.TermId,
        cohort_size: int,
        expected: int,
    ):
        hf = parse_hpo_frequency(term_id)
        assert hf is not None

        actual = hf.compute_numerator(cohort_size)
        assert actual == expected
