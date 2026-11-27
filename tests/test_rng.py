from ecosystem.rng import derive_seed, make_rng


def test_same_seed_is_reproducible() -> None:
    first = make_rng(123)
    second = make_rng(123)

    assert [first.random() for _ in range(10)] == [
        second.random() for _ in range(10)
    ]


def test_different_seeds_diverge() -> None:
    assert make_rng(1).random() != make_rng(2).random()


def test_derive_seed_is_deterministic() -> None:
    first = make_rng(7)
    second = make_rng(7)

    assert derive_seed(first) == derive_seed(second)
