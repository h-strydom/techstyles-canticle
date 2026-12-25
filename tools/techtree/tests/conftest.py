import pytest
from invented_tree import invented

from techtree.tree import Tree


@pytest.fixture(scope="session")
def tree() -> Tree:
    return invented()
