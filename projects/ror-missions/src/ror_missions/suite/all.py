"""Every test of the suite, in the order of its maps."""

from ror_missions.suite.fights import FIGHTS
from ror_missions.suite.flags import FLAGS
from ror_missions.suite.gaia import GAIA
from ror_missions.suite.goods import GOODS
from ror_missions.suite.greece import GREECE
from ror_missions.suite.locked import LOCKED
from ror_missions.suite.marches import MARCHES
from ror_missions.suite.mark import MARK
from ror_missions.suite.orders import ORDERS
from ror_missions.suite.players import PLAYERS
from ror_missions.suite.sea import FLEETS, SEA

ENTRIES = (*FIGHTS, *GAIA, *GOODS, *SEA, *PLAYERS, *FLEETS, *ORDERS, *GREECE, *MARCHES, *FLAGS, *MARK, *LOCKED)
