"""Example API client using Uplink."""

from typing import Self

from pydantic import BaseModel
from requests import HTTPError, Response
from uplink import Body, Consumer, Query, get, json, post, response_handler


class EndpointData(BaseModel):  # type: ignore[explicit-any]
    """Model for endpoint response data."""

    key1: int
    key2: str


@response_handler
def raise_for_status(response: Response) -> Response:
    """Custom response handler for APIClient."""
    response.raise_for_status()
    return response


@raise_for_status
class APIClient(Consumer):
    """Example API client using Uplink."""

    @get("/simple_ep")
    def simple_ep(self) -> EndpointData:  # type: ignore[empty-body]
        """Example of a simple endpoint."""

    @get("/path_ep/{path_arg}/")
    def path_ep(self, path_arg: str) -> EndpointData:  # type: ignore[empty-body]
        """Example endpoint with a path argument."""

    @get("/query_ep/")
    def query_ep(self, query_arg: Query = None) -> EndpointData:  # type: ignore[empty-body]
        """Example endpoint with a query argument."""

    @get("/error_ep/")
    def error_ep(self) -> None:
        """Example endpoint that receives a 500 status code response."""

    @get("/private_ep/{farenheit}/")
    def _private(self, farenheit: int) -> EndpointData:  # type: ignore[empty-body]
        """Example private endpoint method."""

    def public(self, temperature: int) -> int:
        """Public method that provides friendly interface to _private endpoint.

        This pattern allows the interface of the client class to be decoupled from the
        actual API endpoints.
        """
        # can do some pre-processing or transformation of arguments
        # e.g. if the API expects Farenheit but the rest of our code works in Celsius
        # it is covenient to do the conversion here
        farenheit = int((temperature * 9 / 5) + 32)
        data = self._private(farenheit)

        # can also do some post processing of the response
        # can't do this with a response handler if working with the deserealized data
        # e.g. only return a subset of the data
        return data.key1

    @json
    @post("/post_ep/")
    def _private_post(self, **data: Body) -> Response:  # type: ignore[empty-body]
        """Example private POST endpoint method."""

    def post_ep(self, key1: str, key2: float) -> None:
        """Public method that provides typed interface to _private_post endpoint."""
        self._private_post(key1=key1, key2=key2)

    @classmethod
    def from_settings(cls) -> Self:
        """Create a Client instance from settings."""
        # Placeholder for actual settings retrieval
        # can use environment variables, config files, etc.
        # having a classmethod like this is more flexible than using __init__
        base_url = "http://localhost:5000"
        return cls(base_url=base_url)


if __name__ == "__main__":
    client = APIClient.from_settings()

    print("calling simple ep")
    client.simple_ep()
    print("calling path ep")
    client.path_ep("example_path")
    print("calling query ep")
    client.query_ep(query_arg="example_query")
    print("calling post ep")
    client.post_ep(key1="snthr", key2=0.2)
    print("calling public method")
    result = client.public(temperature=25)

    print("calling error ep")
    try:
        client.error_ep()
    except HTTPError as e:
        print(f"Caught error as expected: {e}")
