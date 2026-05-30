# Organization Templates

This directory contains pre-built templates for common organization types. Each template defines default configurations for size, industry, architecture preferences, and more.

## Available Templates

- **saas-startup**: Small SaaS company (10-50 employees)
- **enterprise-retail**: Large retail organization (5000+ employees)

## Planned Templates

- **financial-services**: Bank or financial institution
- **healthcare-provider**: Hospital or healthcare system
- **tech-company**: Medium-sized tech company
- **ecommerce**: Online retail business

## Custom Templates

You can create your own templates by adding a new directory with a `config.yaml` file.

### Template Structure

```
templates/
└── my-template/
    ├── config.yaml          # Template configuration
    └── overrides/           # Optional custom overrides
        ├── docker-compose.yaml
        └── custom-services/
```

### config.yaml Format

```yaml
name: my-template
description: Description of this template
size: medium  # small, medium, large, enterprise
industry: saas  # saas, ecommerce, fintech, healthcare, retail, etc.
employee_count: 150
architecture: microservices  # monolith, microservices, hybrid
cloud_provider: AWS  # AWS, Azure, GCP, or null

# Optional custom configurations
metadata:
  regions: [us-east-1]
  compliance: [SOC2, GDPR]
```
