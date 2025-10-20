"""
Maintainability operator.

Measures the "maintainability" using the Halstead index.
"""
import statistics
from collections import Counter

import radon.cli.harvest as harvesters
from radon.cli import Config

from wily import logger
from wily.operators import BaseOperator, MetricType, Metric


def mode(data):
    """
    Return the modal value of a iterable with discrete values.
    
    If there is more than 1 modal value, arbritrarily return the first top n.
    """
    c = Counter(data)
    mode, freq = c.most_common(1)[0]
    return mode


class MaintainabilityIndexOperator(BaseOperator):
    """MI Operator."""

    name = "maintainability"
    defaults = {
        "exclude": None,
        "ignore": None,
        "min": "A",
        "max": "C",
        "multi": True,
        "show": False,
        "sort": False,
    }

    metrics = (
        Metric("rank", "Maintainability Ranking", str, MetricType.Informational, mode),
        Metric(
            "mi", "Maintainability Index", float, MetricType.AimLow, statistics.mean
        ),
    )

    default_metric_index = 1  # MI

    def __init__(self, config):
        """
        Instantiate a new MI operator.

        :param config: The wily configuration.
        :type  config: :class:`WilyConfig`
        """
        # TODO : Import config from wily.cfg
        logger.debug(f"Using {config.targets} with {self.defaults} for MI metrics")

        self.harvester = harvesters.MIHarvester(
            config.targets, config=Config(**self.defaults)
        )

    def run(self, module, options):
        """
        Run the operator.

        :param module: The target module path.
        :type  module: ``str``

        :param options: Any runtime options.
        :type  options: ``dict``

        :return: The operator results.
        :rtype: ``dict``
        """
        logger.debug(f"Running maintainability index harvester on {module}")
    
        # Use the harvester to collect MI data
        results = {}
    
        try:
            # Harvest the maintainability index data for the module
            harvested_data = list(self.harvester.run([module]))
        
            # Process the harvested data
            for item in harvested_data:
                # Extract the module path and MI data
                module_path = item.get('module', module)
            
                # Get the MI metrics from the harvested data
                mi_value = item.get('mi', 0.0)
                rank = item.get('rank', 'F')
            
                # Store results for this module/file
                if module_path not in results:
                    results[module_path] = {}
            
                # Add the metrics data
                results[module_path]['mi'] = mi_value
                results[module_path]['rank'] = rank
            
        except Exception as e:
            logger.error(f"Error running MI harvester on {module}: {e}")
            # Return empty results on error
            results[module] = {'mi': 0.0, 'rank': 'F'}
    
        return results
