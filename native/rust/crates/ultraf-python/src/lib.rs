//! Small native primitives used by the Python package.
//!
//! The extension deliberately does not embed a Python interpreter.  Request
//! execution remains in the Python application; this crate provides reusable
//! native path primitives and runtime metadata.

use pyo3::prelude::*;
use pyo3::types::{PyAnyMethods, PyDict, PyDictMethods, PyModule};

fn normalize(path: &str) -> String {
    let mut result = String::from("/");
    for segment in path.split('/').filter(|segment| !segment.is_empty()) {
        if result.len() > 1 {
            result.push('/');
        }
        result.push_str(segment);
    }
    result
}

fn is_ascii_digits(value: &str) -> bool {
    !value.is_empty() && value.bytes().all(|byte| byte.is_ascii_digit())
}

fn is_valid_int(value: &str) -> bool {
    is_ascii_digits(value.strip_prefix('-').unwrap_or(value))
}

fn is_valid_float(value: &str) -> bool {
    let value = value.strip_prefix('-').unwrap_or(value);
    let exponent_at = value.find(['e', 'E']);
    let (mantissa, exponent) = match exponent_at {
        Some(index) => (&value[..index], Some(&value[index + 1..])),
        None => (value, None),
    };
    if let Some(exponent) = exponent {
        let exponent = exponent
            .strip_prefix('+')
            .or_else(|| exponent.strip_prefix('-'))
            .unwrap_or(exponent);
        if !is_ascii_digits(exponent) {
            return false;
        }
    }
    if let Some((whole, fraction)) = mantissa.split_once('.') {
        if fraction.contains('.') {
            return false;
        }
        if whole.is_empty() {
            is_ascii_digits(fraction)
        } else {
            is_ascii_digits(whole) && (fraction.is_empty() || is_ascii_digits(fraction))
        }
    } else {
        is_ascii_digits(mantissa)
    }
}

#[pyfunction]
fn available() -> bool {
    true
}

#[pyfunction]
fn version() -> &'static str {
    env!("CARGO_PKG_VERSION")
}

#[pyfunction]
fn request_handle<'py>(request: &Bound<'py, PyDict>) -> PyResult<Bound<'py, PyDict>> {
    // Keep request execution in Python while performing the path boundary
    // transformation natively.
    let result = request.copy()?;
    if let Some(path) = result.get_item("path")? {
        let path = path.str()?.extract::<String>()?;
        result.set_item("path", normalize(&path))?;
    }
    Ok(result)
}

#[pyfunction]
fn normalize_path(path: &str) -> String {
    normalize(path)
}

fn match_parts<'py>(
    py: Python<'py>,
    pattern: &str,
    path: &str,
) -> PyResult<Option<Bound<'py, PyDict>>> {
    let pattern_parts: Vec<&str> = pattern.split('/').filter(|part| !part.is_empty()).collect();
    let path_parts: Vec<&str> = path.split('/').filter(|part| !part.is_empty()).collect();
    if pattern_parts.len() != path_parts.len() {
        return Ok(None);
    }
    let values = PyDict::new(py);
    for (expected, actual) in pattern_parts.iter().zip(path_parts.iter()) {
        if expected.starts_with('{') && expected.ends_with('}') {
            let parameter = &expected[1..expected.len() - 1];
            let (name, converter) = parameter
                .split_once(':')
                .map_or((parameter, "str"), |(name, converter)| (name, converter));
            if name.is_empty() {
                return Err(pyo3::exceptions::PyValueError::new_err(
                    "route parameter name cannot be empty",
                ));
            }
            if converter == "int" && !is_valid_int(actual) {
                return Ok(None);
            }
            if converter == "float" && !is_valid_float(actual) {
                return Ok(None);
            }
            values.set_item(name, *actual)?;
        } else if expected != actual {
            return Ok(None);
        }
    }
    Ok(Some(values))
}

#[pyfunction]
fn match_route<'py>(
    py: Python<'py>,
    pattern: &str,
    path: &str,
) -> PyResult<Option<Bound<'py, PyDict>>> {
    match_parts(py, pattern, path)
}

#[pyfunction]
fn runtime_info(py: Python<'_>) -> PyResult<Bound<'_, PyDict>> {
    let values = PyDict::new(py);
    values.set_item("implementation", "rust")?;
    values.set_item("version", env!("CARGO_PKG_VERSION"))?;
    Ok(values)
}

#[pymodule]
fn _native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(available, module)?)?;
    module.add_function(wrap_pyfunction!(version, module)?)?;
    module.add_function(wrap_pyfunction!(request_handle, module)?)?;
    module.add_function(wrap_pyfunction!(normalize_path, module)?)?;
    module.add_function(wrap_pyfunction!(match_route, module)?)?;
    module.add_function(wrap_pyfunction!(runtime_info, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::{is_valid_float, is_valid_int, normalize};

    #[test]
    fn path_normalization_matches_the_python_boundary() {
        assert_eq!(normalize("//users///42"), "/users/42");
        assert_eq!(normalize(""), "/");
    }

    #[test]
    fn numeric_routes_use_the_same_ascii_grammar_as_python() {
        for value in ["42", "-42"] {
            assert!(is_valid_int(value));
        }
        for value in ["+42", "１", "", "-"] {
            assert!(!is_valid_int(value));
        }
        for value in ["1.0", ".5", "1.", "1e3", "1e+3", "-1.2E-3"] {
            assert!(is_valid_float(value), "{value}");
        }
        for value in ["+42", "１", "NaN", "inf", "-inf", "1e", "."] {
            assert!(!is_valid_float(value), "{value}");
        }
    }
}
