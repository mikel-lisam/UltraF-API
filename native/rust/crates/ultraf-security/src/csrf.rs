pub fn token_matches(expected: &str, actual: &str) -> bool {
    expected == actual && !expected.is_empty()
}
