import pytest
import requests

from uplink_exemplar.client import APIClient, EndpointData


@pytest.fixture(autouse=True)
def patch_request_session(mocker):
    """Backstop that raises an error if an un-mocked http request is attempted."""
    return mocker.patch(
        "requests.Session.send",
        side_effect=RuntimeError(
            "Un-mocked HTTP request, tests should never make it here."
        ),
    )


TEST_URL = "http://example.com"
"""A base URL for testing purposes."""


DATA = EndpointData(key1=1, key2="value")
"""An EndpointData instance for testing."""


class MockResponse(requests.Response):
    """A mock response that returns predefined data.

    The mock for this example is simple as all endpoints return the same data.
    """

    def raise_for_status(self):
        """Mock raise_for_status does nothing (indicates success)."""

    def json(self):
        """Return predefined data as JSON."""
        return DATA.model_dump()


class ErrorResponse(requests.Response):
    """A mock response that simulates an error response."""

    def raise_for_status(self):
        """Mock raise_for_status raises an HTTPError."""
        raise requests.HTTPError("Internal Server Error")


@pytest.fixture
def client():
    """A client for testing purposes."""
    return APIClient(base_url=TEST_URL)


@pytest.fixture
def request_mock(mocker):
    """Mock requests.Session.request to return a MockResponse."""
    return mocker.patch("requests.Session.request", return_value=MockResponse())


@pytest.fixture
def error_request_mock(mocker):
    """Mock requests.Session.request to return an ErrorResponse."""
    return mocker.patch("requests.Session.request", return_value=ErrorResponse())


def test_simple_ep(client, request_mock):
    """Test a simple endpoint call."""
    response = client.simple_ep()
    assert response == DATA
    request_mock.assert_called_once_with(method="GET", url=f"{TEST_URL}/simple_ep")


def test_path_ep(client, request_mock):
    """Test an endpoint with a path parameter."""
    value = "value1"
    response = client.path_ep(path_arg=value)
    assert response == DATA
    request_mock.assert_called_once_with(
        method="GET", url=f"{TEST_URL}/path_ep/{value}/"
    )


def test_query_ep(client, request_mock):
    """Test an endpoint with a query parameter."""
    value = "value1"
    response = client.query_ep(query_arg=value)
    assert response == DATA
    request_mock.assert_called_once_with(
        method="GET", url=f"{TEST_URL}/query_ep/", params={"query_arg": value}
    )


def test_private(client, request_mock):
    """Test accessing the _private endpoint."""
    response = client._private(33)
    assert response == DATA
    request_mock.assert_called_once_with(method="GET", url=f"{TEST_URL}/private_ep/33/")


def test_public(client, mocker):
    """Test accessing the public endpoint wrapper."""
    private_method_mock = mocker.patch.object(
        client, "_private", autospec=True, return_value=DATA
    )
    response = client.public(1)
    private_method_mock.assert_called_once_with(33)
    assert response == DATA.key1


def test_private_post(client, request_mock):
    """Test private POST endpoint with a body."""
    post_data = {"data": "value"}
    response = client._private_post(**post_data)
    assert response == DATA
    request_mock.assert_called_once_with(
        method="POST",
        url=f"{TEST_URL}/post_ep/",
        json=post_data,
    )


def test_post_ep(client, mocker):
    """Test public POST endpoint wrapper."""
    private_method_mock = mocker.patch.object(
        client, "_private_post", autospec=True, return_value=DATA
    )
    response = client.post_ep("value", 3.14)
    private_method_mock.assert_called_once_with(key1="value", key2=3.14)
    assert response == DATA


def test_error_ep(client, error_request_mock):
    """Test an endpoint that returns an error response."""
    with pytest.raises(requests.HTTPError):
        client.error_ep()
