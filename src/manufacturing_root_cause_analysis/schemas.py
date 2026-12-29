"""PyArrow schemas for every table the jobs read or write."""

import pyarrow as pa

PRODUCTION_DATA = pa.schema(
    [
        pa.field("id", pa.int64()),
        pa.field("raw_material", pa.int32()),
        pa.field("worker", pa.int32()),
        pa.field("machine", pa.int32()),
        pa.field("material", pa.int32()),
        pa.field("chamber_temperature_c", pa.float64()),
        pa.field("chamber_humidity", pa.float64()),
        pa.field("chamber_pressure_hpa", pa.float64()),
        pa.field("position_alignment_mm", pa.float64()),
        pa.field("force_torque_n", pa.float64()),
        pa.field("temperature_c", pa.float64()),
        pa.field("dimensions", pa.int32()),
        pa.field("torque_checks", pa.int32()),
        pa.field("visual_inspection", pa.int32()),
        pa.field("quality", pa.int32()),
    ]
)

GRAPH_NODES = pa.schema(
    [
        pa.field("node", pa.string()),
        pa.field("node_type", pa.string()),
    ]
)

GRAPH_EDGES = pa.schema(
    [
        pa.field("source", pa.string()),
        pa.field("target", pa.string()),
    ]
)

MODEL_MECHANISMS = pa.schema(
    [
        pa.field("node", pa.string()),
        pa.field("mechanism", pa.string()),
        pa.field("prediction_model", pa.string()),
        pa.field("parents", pa.list_(pa.string())),
    ]
)

DEFECT_ATTRIBUTIONS = pa.schema(
    [
        pa.field("product_id", pa.int64()),
        pa.field("target_node", pa.string()),
        pa.field("node", pa.string()),
        pa.field("attribution", pa.float64()),
    ]
)

QUALITY_DROP_ATTRIBUTION = pa.schema(
    [
        pa.field("node", pa.string()),
        pa.field("target_node", pa.string()),
        pa.field("estimate", pa.float64()),
        pa.field("ci_low", pa.float64()),
        pa.field("ci_high", pa.float64()),
    ]
)

PRODUCT_ATTRIBUTION = pa.schema(
    [
        pa.field("product_id", pa.int64()),
        pa.field("target_node", pa.string()),
        pa.field("node", pa.string()),
        pa.field("attribution", pa.float64()),
    ]
)

DISCOVERED_EDGES = pa.schema(
    [
        pa.field("source", pa.string()),
        pa.field("target", pa.string()),
        pa.field("source_endpoint", pa.string()),
        pa.field("target_endpoint", pa.string()),
    ]
)

QUALITY_SUMMARY = pa.schema(
    [
        pa.field("quality_check", pa.string()),
        pa.field("defects", pa.int64()),
        pa.field("products", pa.int64()),
        pa.field("defect_rate", pa.float64()),
    ]
)

FEATURE_CORRELATIONS = pa.schema(
    [
        pa.field("feature", pa.string()),
        pa.field("correlation_with_quality", pa.float64()),
    ]
)

ROOT_CAUSE_RANKING = pa.schema(
    [
        pa.field("root_cause", pa.string()),
        pa.field("mean_attribution", pa.float64()),
        pa.field("mean_absolute_attribution", pa.float64()),
        pa.field("products", pa.int64()),
        pa.field("top_cause_products", pa.int64()),
    ]
)
