# AI-related Disclosure & Firm Performance


ExInt II: Research Designs in SME Research | WU Vienna | SS 2026

## Research Question

Does R&D intensity influence firm performance among listed firms?

More specifically, this project investigates whether firms with higher R&D intensity show higher accounting-based performance, measured by Return on Assets (RoA).


## Theoretical Background

| Theory / Literature Stream | Key Claim | Implication for AI Disclosure–Performance |
|---|---|---|
| AI-related disclosure and firm performance | Firms increasingly report on artificial intelligence as part of their strategic and technological positioning. | AI-related disclosure can be used as a text-based indicator of a firm's AI orientation or AI focus. |
| Textual analysis of corporate reports | Annual reports and 10-K filings contain relevant information about firm strategy, innovation and technological focus. | AI-related keywords in corporate reports can be extracted and transformed into measurable variables. |
| Resource-based view / capability perspective | Digital and AI-related capabilities may help firms improve efficiency, innovation and decision-making. | A higher level of AI-related disclosure may be associated with stronger firm performance. |
| Narrative disclosure literature | Corporate disclosure does not only provide financial information, but also communicates strategic priorities and expectations. | AI-related disclosure may reflect either actual AI-related activities or strategic communication. |
| Firm performance research | Firm performance can be measured through accounting-based and market-based indicators. | ROA, Tobin's Q, sales growth or operating margin may be used as dependent variables. |

## Hypotheses

H1: R&D intensity is positively associated with firm performance.


## Variables

### Dependent variable (Y)

| Construct | Data Item(s) | Formula | Source |
|---|---|---|---|
| Return on Assets (RoA) | `IB`, `AT` | `IB / AT` | WRDS / Compustat |

### Independent variable (X)

| Construct | Data Item(s) | Formula | Source |
|---|---|---|---|
| R&D Intensity | `XRD`, `AT` | `XRD / AT` | WRDS / Compustat |

### Controls

| Construct | Data Item(s) | Formula | Source |
|---|---|---|---|
| Firm size | `AT` | `log(AT)` | WRDS / Compustat |
| Leverage | `DLTT`, `DLC`, `SEQ` | `(DLTT + DLC) / SEQ` | WRDS / Compustat |
| Industry | `SICH` | categorical | WRDS / Compustat |
| Year | `FYEAR` | categorical | WRDS / Compustat |

## Data

| Item | Detail |
|---|---|
| Source | WRDS / Compustat Global |
| Table | comp_global_daily.g_funda |
| Downloaded | 2026-05-28 |
| License | WRDS subscriber agreement |
| Fiscal years | 2015–2024 |
| Raw rows | 338,462 |
| Clean rows | 26,090 |
| Clean columns | 444 |
| Firms | 3,430 |
| Countries | 46 |
| Currency filter | EUR only |

## Key References

| Reference | Research Context | Key Concept | Relevance for This Project |
|---|---|---|---|
| Wernerfelt (1984) | Resource-based view of the firm | Firm resources and competitive advantage | Provides the theoretical foundation for treating R&D as a strategic firm-specific resource. |
| Barney (1991) | Resource-based view and sustained competitive advantage | Valuable, rare, inimitable and non-substitutable resources | Supports the argument that R&D-related knowledge assets can contribute to competitive advantage and firm performance. |
| Cohen and Levinthal (1990) | Innovation, learning and absorptive capacity | Absorptive capacity, R&D, knowledge assimilation | Explains why R&D investment can build firm capabilities and improve the ability to exploit external knowledge. |
| Artz et al. (2010) | R&D, patents, product innovation and firm performance | R&D investment, innovation output, firm performance | Provides direct empirical evidence on the longitudinal relationship between R&D activity and performance outcomes. |
| Lin et al. (2006) | R&D intensity and financial performance | R&D intensity, commercialization orientation, financial performance | Closely matches the project’s independent variable and performance outcome logic. |
| Ehie and Olibe (2010) | R&D investment and firm value | R&D investment, firm value, industry differences | Supports the empirical link between R&D spending and firm-level financial outcomes. |
| Wooldridge (2010) | Econometric methods for panel data | Fixed effects, panel data estimation | Justifies the use of panel-data methods and fixed effects. |
| Petersen (2009) | Finance panel data methodology | Clustered standard errors | Justifies clustering standard errors at the firm level in firm-year panel data. |
| Tukey (1977) | Exploratory data analysis | Outliers, robust data treatment | Provides a methodological basis for outlier handling and winsorizing. |