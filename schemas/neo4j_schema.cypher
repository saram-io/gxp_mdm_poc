
// ============================================
// GxP Master Data Management - Neo4j Graph Model
// GAMP 5 2nd Ed + FDA CSA Ready
// ============================================

// Constraints - Ensure uniqueness (MDM golden record)
CREATE CONSTRAINT sys_id_unique IF NOT EXISTS FOR (s:ComputerizedSystem) REQUIRE s.system_id IS UNIQUE;
CREATE CONSTRAINT supplier_id_unique IF NOT EXISTS FOR (sup:Supplier) REQUIRE sup.supplier_id IS UNIQUE;
CREATE CONSTRAINT clause_id_unique IF NOT EXISTS FOR (r:RegulationClause) REQUIRE r.clause_id IS UNIQUE;
CREATE CONSTRAINT record_id_unique IF NOT EXISTS FOR (e:ElectronicRecord) REQUIRE e.record_id IS UNIQUE;

// Indexes for AI agent fast traversal
CREATE INDEX sys_gxp_impact IF NOT EXISTS FOR (s:ComputerizedSystem) ON (s.gxp_impact);
CREATE INDEX sys_gamp IF NOT EXISTS FOR (s:ComputerizedSystem) ON (s.gamp_category);
CREATE INDEX sys_status IF NOT EXISTS FOR (s:ComputerizedSystem) ON (s.validation_status);

// --- Sample Data Creation for MVP ---

// Suppliers
MERGE (vVeeva:Supplier {supplier_id: 'SUP-VEEVA', supplier_name: 'Veeva Systems', supplier_type: 'COTS Vendor', soc2_available: true})
MERGE (vBench:Supplier {supplier_id: 'SUP-BENCH', supplier_name: 'Benchling', supplier_type: 'COTS Vendor', soc2_available: true})
MERGE (vAWS:Supplier {supplier_id: 'SUP-AWS', supplier_name: 'AWS', supplier_type: 'Cloud Provider', soc2_available: true})

// Regulation Master Data - Ground truth to prevent LLM hallucination
MERGE (r11a:RegulationClause {clause_id: '21CFR11.10a', regulation: '21 CFR Part 11', clause_number: '11.10(a)', title: 'Validation', requirement_text: 'Validation of systems to ensure accuracy, reliability, consistent intended performance'})
MERGE (r11b:RegulationClause {clause_id: '21CFR11.10b', regulation: '21 CFR Part 11', clause_number: '11.10(b)', title: 'Audit Trail', requirement_text: 'Ability to generate accurate and complete copies of records and secure, computer-generated, time-stamped audit trails'})
MERGE (r11e:RegulationClause {clause_id: '21CFR11.10g', regulation: '21 CFR Part 11', clause_number: '11.10(g)', title: 'Device Checks / Authority Checks', requirement_text: 'Use of authority checks to ensure only authorized individuals can use system'})
MERGE (a11_7:RegulationClause {clause_id: 'ANNEX11.7', regulation: 'EU Annex 11', clause_number: '7', title: 'Data Storage - Audit Trail', requirement_text: 'Audit trail for GxP relevant data changes - who, when, old/new value, reason'})
MERGE (csa_high:RegulationClause {clause_id: 'CSA-HIGH', regulation: 'FDA CSA', clause_number: 'High Risk', title: 'Critical Thinking - High Risk', requirement_text: 'High risk GxP function requires robust assurance: scripted testing with documented evidence'})

// Systems
MERGE (sQMS:ComputerizedSystem {system_id: 'SYS-VEEVA-QMS-001', system_name: 'Veeva Vault QMS', vendor: 'Veeva', version: '24R2.1', gamp_category: 'Cat4-Configurable', gxp_impact: 'Direct', validation_status: 'Validated', part11_applicable: true})
MERGE (sLIMS:ComputerizedSystem {system_id: 'SYS-BENCH-LIMS-002', system_name: 'Benchling LIMS', vendor: 'Benchling', version: '2024.11', gamp_category: 'Cat4-Configurable', gxp_impact: 'Direct', validation_status: 'Validated', part11_applicable: true})
MERGE (sERP:ComputerizedSystem {system_id: 'SYS-SAP-003', system_name: 'SAP S/4HANA', vendor: 'SAP', version: '2023 FPS02', gamp_category: 'Cat4-Configurable', gxp_impact: 'Direct', validation_status: 'Validated', part11_applicable: true})

// Relationships
MERGE (sQMS)-[:SUPPLIED_BY]->(vVeeva)
MERGE (sLIMS)-[:SUPPLIED_BY]->(vBench)
MERGE (sQMS)-[:HOSTED_ON]->(vAWS)

// GxP Functions
MERGE (f1:GxPFunction {function_id: 'FUNC-QMS-001', function_name: 'Deviation CAPA with e-signature', is_gxp_critical: true, risk_level: 'High'})
MERGE (sQMS)-[:HAS_FUNCTION]->(f1)
MERGE (f1)-[:REGULATED_BY]->(r11a)
MERGE (f1)-[:REGULATED_BY]->(r11b)
MERGE (f1)-[:REGULATED_BY]->(csa_high)

// Electronic Records
MERGE (er1:ElectronicRecord {record_id: 'REC-QMS-001', record_type: 'Deviation Record', is_gxp_record: true, retention_years: 15})
MERGE (sQMS)-[:GENERATES]->(er1)
MERGE (er1)-[:REQUIRES_CONTROL]->(r11b)
MERGE (er1)-[:REQUIRES_CONTROL]->(a11_7)

// Data Flows - Critical for Change Impact
MERGE (flow1:DataFlow {flow_id: 'FLOW-001', interface_type: 'API', is_gxp_data: true, data_entities: ['Batch ID', 'Deviation ID']})
MERGE (sQMS)-[:SENDS_VIA]->(flow1)-[:TO]->(sERP)

// --- AI Agent Query Examples ---

// Query 1: For Change Impact Agent - What does this system impact?
// MATCH (s:ComputerizedSystem {system_id: 'SYS-VEEVA-QMS-001'})-[:HAS_FUNCTION]->(f:GxPFunction)
// MATCH (s)-[:GENERATES]->(e:ElectronicRecord)
// MATCH (s)-[r]-(connected)
// RETURN s, f, e, connected

// Query 2: What regulations apply to this change?
// MATCH (s:ComputerizedSystem)-[:HAS_FUNCTION]->(f)-[:REGULATED_BY]->(reg:RegulationClause)
// WHERE s.system_id IN $impacted_system_ids
// RETURN DISTINCT reg.clause_id, reg.requirement_text

// Query 3: Blast radius of a change - traverse data flows
// MATCH (s:ComputerizedSystem {system_id: $changed_system})-[:SENDS_VIA*1..3]->(downstream:ComputerizedSystem)
// WHERE downstream.gxp_impact = 'Direct'
// RETURN downstream
