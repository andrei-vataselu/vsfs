# VSFS command status

Package version: `0.1.dev2+g95b340749.d20260712`

| Domain | Command | Status | Planned version | Description |
| --- | --- | --- | --- | --- |
| setup | setup | implemented |  | Create or update vsfs.yaml interactively or non-interactively. |
| setup | validate | implemented |  | Validate vsfs.yaml against the VSFS configuration schema. |
| meta | version | implemented |  | Show VSFS version, Python runtime, and install metadata. |
| meta | status | implemented |  | Show implementation status of all CLI commands from the registry. |
| meta | help | implemented |  | Overview of VSFS commands and contributor hints. |
| auth | login | stub | 0.2.0 | Authenticate to cloud providers and VSFS services. |
| scanning | scan | stub | 0.2.0 | Scan repositories for API surface and schema artifacts. |
| scanning | watch | stub | 0.2.0 | Monitor repositories on a schedule for API changes. |
| agents | ask | stub | 0.3.0 | Ask questions with VSFS Bedrock agents over the knowledge graph. |
| agents | explore | stub | 0.3.0 | Browse the Neo4j knowledge graph interactively. |
| agents | analyze | stub | 0.3.0 | Run change-impact analysis on detected API shifts. |
| governance | policy | stub | 0.3.0 | Evaluate policy rules against graph and scan results. |
| governance | audit | stub | 0.3.0 | Audit trails and compliance views for API changes. |
| infra | aws deploy | stub | 0.2.0 | Deploy the VSFS CloudFormation stack to AWS. |
| infra | aws config | stub | 0.2.0 | Show effective AWS deploy settings from vsfs.yaml. |
| infra | aws status | stub | 0.2.0 | Report CloudFormation stack status for VSFS infrastructure. |
| infra | aws destroy | stub | 0.2.0 | Tear down the VSFS CloudFormation stack. |
| infra | neo4j connect | planned | 0.3.0 | Verify and persist Neo4j connectivity from vsfs.yaml. |
| infra | neo4j status | planned | 0.3.0 | Report Neo4j cluster health and graph statistics. |
