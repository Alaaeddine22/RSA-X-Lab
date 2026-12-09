from src.challenge.generator import new_challenge
from src.challenge.validator import validate_answer


def test_challenge_validates_without_exposing_response_in_repr():
    challenge = new_challenge()
    answer = str(pow(challenge.plaintext, challenge.public.exponent, challenge.public.modulus))
    assert validate_answer(challenge, answer)
    assert validate_answer(challenge, f" {answer} ")
    assert "expected_ciphertext" not in repr(challenge)
    for invalid in ("", "-1", "9" * 1000, "٠", str((int(answer) + 1) % challenge.public.modulus)):
        assert not validate_answer(challenge, invalid)
