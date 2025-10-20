"""
Raw statistics operator.

Includes insights like lines-of-code, number of comments. Does not measure complexity.
"""
import radon.cli.harvest as harvesters
from radon.cli import Config

from wily import logger
from wily.operators import BaseOperator, MetricType, Metric


class RawMetricsOperator(BaseOperator):
    """Raw Metrics Operator."""

    name = "raw"
    defaults = {"exclude": None, "ignore": None, "summary": False}
    metrics = (
        Metric("loc", "Lines of Code", int, MetricType.Informational, sum),
        Metric("lloc", "L Lines of Code", int, MetricType.AimLow, sum),
        Metric("sloc", "S Lines of Code", int, MetricType.AimLow, sum),
        Metric("comments", "Multi-line comments", int, MetricType.AimHigh, sum),
        Metric("multi", "Multi lines", int, MetricType.Informational, sum),
        Metric("blank", "blank lines", int, MetricType.Informational, sum),
        Metric(
            "single_comments",
            "Single comment lines",
            int,
            MetricType.Informational,
            sum,
        ),
    )
    default_metric_index = 0  # LOC

    def __init__(self, config):
        """
        Instantiate a new raw operator.

        :param config: The wily configuration.
        :type  config: :class:`WilyConfig`
        """
        # TODO: Use config from wily.cfg for harvester
        logger.debug(f"Using {config.targets} with {self.defaults} for Raw metrics")
        self.harvester = harvesters.RawHarvester(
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
        logger.debug(f"Running raw metrics on {module}")
        results = {}
    
        # Use the harvester to get raw metrics for the module
        try:
            raw_results = self.harvester.gobble([module])
            for result in raw_results:
                # Extract the metrics from the result
                if hasattr(result, 'loc'):
                    results[module] = {
                        'loc': result.loc,
                        'lloc': result.lloc, 
                        'sloc': result.sloc,
                        'comments': result.comments,
                        'multi': result.multi,
                        'blank': result.blank,
                        'single_comments': getattr(result, 'single_comments', 0)
                    }
                break  # We expect only one result for the single module
        except Exception as e:
            logger.debug(f"Error harvesting raw metrics for {module}: {e}")
            results[module] = {
                'loc': 0,
                'lloc': 0,
                'sloc': 0, 
                'comments': 0,
                'multi': 0,
                'blank': 0,
                'single_comments': 0
            }
    
        return results
