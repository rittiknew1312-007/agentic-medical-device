MERGE (d:Device {name: "Infusion Pump X200"})
SET d.type = "Class II medical device";

MERGE (f1:FailureMode {name: "Battery overheating"})
SET f1.category = "Power subsystem";

MERGE (f2:FailureMode {name: "Charging dock thermal damage"})
SET f2.category = "Charging subsystem";

MERGE (h1:Hazard {name: "Thermal event during battery charging"})
SET h1.severity = "High";

MERGE (h2:Hazard {name: "Electrical or thermal event at charging interface"})
SET h2.severity = "High";

MERGE (harm1:Harm {name: "User burn"})
MERGE (harm2:Harm {name: "Therapy interruption"})

MERGE (rc1:RiskControl {name: "Battery management system temperature cutoff"})
MERGE (rc2:RiskControl {name: "Charging dock thermal sensor"})
MERGE (rc3:RiskControl {name: "IFU charging warnings"})

MERGE (d)-[:HAS_FAILURE_MODE]->(f1)
MERGE (d)-[:HAS_FAILURE_MODE]->(f2)
MERGE (f1)-[:CAN_CAUSE]->(h1)
MERGE (f2)-[:CAN_CAUSE]->(h2)
MERGE (h1)-[:MAY_RESULT_IN]->(harm1)
MERGE (h1)-[:MAY_RESULT_IN]->(harm2)
MERGE (h1)-[:MITIGATED_BY]->(rc1)
MERGE (h1)-[:MITIGATED_BY]->(rc2)
MERGE (h1)-[:MITIGATED_BY]->(rc3)
MERGE (h2)-[:MITIGATED_BY]->(rc2);

MERGE (c2:Complaint {id: "C002"})
SET c2.summary = "Nurse reported overheating near the battery compartment during overnight charge.",
    c2.severity = "High",
    c2.failure_mode = "Battery overheating";

MERGE (c4:Complaint {id: "C004"})
SET c4.summary = "Charging dock smelled burnt and the device was removed from service.",
    c4.severity = "High",
    c4.failure_mode = "Charging dock thermal damage";

MERGE (c6:Complaint {id: "C006"})
SET c6.summary = "Device shut down during therapy after battery temperature alert.",
    c6.severity = "High",
    c6.failure_mode = "Battery overheating";

MERGE (d)-[:HAS_COMPLAINT]->(c2)
MERGE (d)-[:HAS_COMPLAINT]->(c4)
MERGE (d)-[:HAS_COMPLAINT]->(c6)
MERGE (c2)-[:INDICATES]->(f1)
MERGE (c4)-[:INDICATES]->(f2)
MERGE (c6)-[:INDICATES]->(f1);

