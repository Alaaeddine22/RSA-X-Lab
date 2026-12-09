from src.education import division_example, fermat_example, gcd_examples, rsa_vector_example


def test_fixed_divisions_include_the_non_divisor():
    assert division_example() == ((221, 11, 20, 1), (221, 13, 17, 0), (221, 17, 13, 0))


def test_fermat_identity_from_known_factors():
    n, a, b = fermat_example()
    assert (n, a, b) == (221, 15, 2)
    assert n == a**2 - b**2


def test_fixed_gcd_includes_coprime_control():
    assert gcd_examples() == ((143, 187, 11), (143, 85, 1))


def test_reference_vector_reuses_existing_rsa_operations():
    result = rsa_vector_example()
    assert result.valid and result.totient == 46620
    assert result.decrypted == 42 and result.expected_ciphertext == result.ciphertext == 46910
    assert (result.pair.public.exponent * result.pair.private.exponent) % result.totient == 1
