# Statistics shortcuts

On the question screen press **2nd**, choose a category, then a topic. A menu
page has seven numbered entries. **Right** opens page two; **Left** returns.
**MODE** goes back. Selecting a topic inserts a prompt at the cursor without
sending it. Enter inputs in the displayed order, then press **ENTER**.

These are AI prompt templates for study, not built-in offline calculations.
For exams, AI and the external computer connection must be explicitly allowed.

## Examples

| Goal | Keys | Type after the inserted prompt |
| --- | --- | --- |
| P(X=3), binomial n=10, p=.4 | 2nd → 4 → 4 | `10,.4,=3` |
| P(X>12), normal mean 10, SD 2 | 2nd → 5 → 2 | `10,2,>12` |
| P(T>5), exponential rate .2 | 2nd → 6 → Right → 1 | `.2,>5` |
| Mean of 2, 5, 8 | 2nd → 1 → 1 | `2,5,8` |

Use explicit event syntax: `=3`, `>=3`, `<5`, or `2<=X<=6`. For probability
pairs use `0:.2,1:.8`. Gamma uses **shape, rate**, Weibull uses **shape, scale**,
normal uses **standard deviation**, and geometric/negative binomial prompts
count **trials including the success**. State a different convention explicitly.
For complex supports or joint distributions, spell out the valid region and
ask for clarification if the 240-character prompt limit is too short.

## Typing

| Key | Character/action |
| --- | --- |
| ALPHA | Toggle ABC / 123; numeric templates automatically select 123 |
| Y= | `<` |
| WINDOW | `>` |
| STO in 123 | `=` |
| TRACE | Space |
| GRAPH | `:` |
| ZOOM | Vertical bar, for conditional probability |
| 0 in ABC | Space |
| (-) in ABC | `?` |
| Left / Right | Move the editor cursor |
| DEL | Delete before cursor |

## All presets

The table is generated from the calculator source. `123` indicates numeric
entry after insertion; `ABC` indicates letters. You can toggle modes anytime.

### 1. Descriptive

| Keys after 2nd | Topic | Inserted prompt | Mode |
| --- | --- | --- | --- |
| 1 → 1 | Mean | `MEAN DATA:` | 123 |
| 1 → 2 | Median | `MEDIAN DATA:` | 123 |
| 1 → 3 | IQR/quartiles | `IQR Q1 Q3; DATA:` | 123 |
| 1 → 4 | Std dev (sample) | `SAMPLE STD DEV; DATA:` | 123 |
| 1 → 5 | Std dev (population) | `POPULATION STD DEV; DATA:` | 123 |
| 1 → 6 | Histogram | `HISTOGRAM; DATA OR BINS:` | 123 |
| 1 → 7 | Boxplot | `BOXPLOT; DATA:` | 123 |
| 1 → Right → 1 | Full summary | `MEAN MEDIAN IQR SD; DATA:` | 123 |

### 2. Counting & rules

| Keys after 2nd | Topic | Inserted prompt | Mode |
| --- | --- | --- | --- |
| 2 → 1 | Basic prob rules | `BASIC PROBABILITY; GIVEN AND EVENT:` | ABC |
| 2 → 2 | Permutations nPr | `PERMUTATION; N,R:` | 123 |
| 2 → 3 | Combinations nCr | `COMBINATION; N,R:` | 123 |
| 2 → 4 | Multinomial coeff | `MULTINOM COEFFICIENT; N,COUNTS:` | 123 |
| 2 → 5 | Complement | `COMPLEMENT; P(A):` | 123 |
| 2 → 6 | Inclusion-exclusion | `INCLUSION EXCLUSION; P(A),P(B),P(A AND B):` | 123 |
| 2 → 7 | Conditional prob | `CONDITIONAL P(A\|B); P(A AND B),P(B):` | 123 |
| 2 → Right → 1 | Total probability | `TOTAL PROB; PRIOR,LIKELIHOOD PAIRS:` | 123 |
| 2 → Right → 2 | Bayes theorem | `BAYES; PRIOR,LIKELIHOOD PAIRS,TARGET:` | ABC |

### 3. Indep & random vars

| Keys after 2nd | Topic | Inserted prompt | Mode |
| --- | --- | --- | --- |
| 3 → 1 | Independence | `INDEP CHECK; P(A),P(B),P(A AND B):` | 123 |
| 3 → 2 | Mutual independence | `MUTUAL INDEP; EVENTS AND JOINT PROBS:` | ABC |
| 3 → 3 | System reliability | `SYS RELIABILITY; SERIES/PARALLEL,PROBS:` | ABC |
| 3 → 4 | RV type | `DISCRETE OR CONTINUOUS RV; DESCRIPTION:` | ABC |
| 3 → 5 | PMF | `PMF; X:P PAIRS OR FORMULA,EVENT:` | ABC |
| 3 → 6 | Discrete CDF | `DISCRETE CDF; X:P PAIRS,X:` | ABC |
| 3 → 7 | Bernoulli | `BERNOULLI; P,EVENT:` | 123 |
| 3 → Right → 1 | Geometric | `GEOMETRIC; P,EVENT (TRIALS):` | 123 |

### 4. Discrete & moments

| Keys after 2nd | Topic | Inserted prompt | Mode |
| --- | --- | --- | --- |
| 4 → 1 | Expected value | `EXPECTED VALUE; X:P PAIRS:` | 123 |
| 4 → 2 | Variance | `VARIANCE; X:P PAIRS:` | 123 |
| 4 → 3 | LOTUS | `LOTUS; X:P PAIRS,G(X):` | ABC |
| 4 → 4 | Binomial | `BINOMIAL; N,P,EVENT:` | 123 |
| 4 → 5 | Hypergeometric | `HYPERGEOMETRIC; POP,K,DRAWS,EVENT:` | 123 |
| 4 → 6 | Negative binomial | `NEG BINOM; R,P,EVENT (TRIALS):` | 123 |
| 4 → 7 | Poisson | `POISSON; LAMBDA,EVENT:` | 123 |
| 4 → Right → 1 | Poisson binom approx | `POISSON APPROX BINOMIAL; N,P,EVENT:` | 123 |
| 4 → Right → 2 | Poisson additivity | `POISSON ADD; LAMBDAS,EVENT:` | 123 |

### 5. Normal distribution

| Keys after 2nd | Topic | Inserted prompt | Mode |
| --- | --- | --- | --- |
| 5 → 1 | Standard normal | `STANDARD NORMAL; Z EVENT:` | 123 |
| 5 → 2 | Normal probability | `NORMAL; MU,SD,EVENT:` | 123 |
| 5 → 3 | Z score | `Z SCORE; X,MU,SD:` | 123 |
| 5 → 4 | Empirical rule | `EMPIRICAL RULE; MU,SD,INTERVAL:` | 123 |
| 5 → 5 | Linear combination | `LINEAR COMBO; COEFFS,MEANS,SDS,CORR:` | 123 |
| 5 → 6 | Q-Q plot | `NORMAL QQ PLOT; DATA:` | 123 |
| 5 → 7 | Normal binom approx | `NORMAL APPROX BINOMIAL; N,P,EVENT:` | 123 |

### 6. Continuous

| Keys after 2nd | Topic | Inserted prompt | Mode |
| --- | --- | --- | --- |
| 6 → 1 | PDF probability | `PDF; F(X),SUPPORT,EVENT:` | ABC |
| 6 → 2 | Continuous uniform | `CONT UNIFORM; A,B,EVENT:` | 123 |
| 6 → 3 | Continuous CDF | `CONT CDF; F(X),SUPPORT,X:` | ABC |
| 6 → 4 | Percentile | `PERCENTILE; PDF/CDF,SUPPORT,P:` | ABC |
| 6 → 5 | Continuous mean | `CONT EXPECTED; F(X),SUPPORT:` | ABC |
| 6 → 6 | Continuous variance | `CONT VAR; F(X),SUPPORT:` | ABC |
| 6 → 7 | Independent cont RVs | `INDEP CONT RV; DISTRIBUTIONS,EVENT:` | ABC |
| 6 → Right → 1 | Exponential | `EXPONENTIAL; RATE,EVENT:` | 123 |
| 6 → Right → 2 | Gamma | `GAMMA; SHAPE,RATE,EVENT:` | 123 |
| 6 → Right → 3 | Weibull | `WEIBULL; SHAPE,SCALE,EVENT:` | 123 |

### 7. Joint distributions

| Keys after 2nd | Topic | Inserted prompt | Mode |
| --- | --- | --- | --- |
| 7 → 1 | Joint PMF | `JOINT PMF; TABLE,EVENT:` | ABC |
| 7 → 2 | Joint PDF | `JOINT PDF; F(X,Y),SUPPORT,EVENT:` | ABC |
| 7 → 3 | Double integral | `DOUBLE INTEGRAL; F(X,Y),BOUNDS:` | ABC |
| 7 → 4 | Marginal PMF | `MARGINAL PMF; JOINT TABLE,TARGET:` | ABC |
| 7 → 5 | Marginal PDF | `MARGINAL PDF; DENSITY,SUPPORT,TARGET:` | ABC |
| 7 → 6 | Joint independence | `JOINT INDEP; TABLE/DENSITY,SUPPORT:` | ABC |
| 7 → 7 | Multinomial dist | `MULTINOM DIST; N,PROBS,COUNTS:` | 123 |
| 7 → Right → 1 | Conditional PMF | `COND PMF; TABLE,TARGET,GIVEN:` | ABC |
| 7 → Right → 2 | Conditional PDF | `COND PDF; DENSITY,SUPPORT,TARGET,GIVEN:` | ABC |
| 7 → Right → 3 | Conditional prob | `COND PROB; JOINT,TARGET,GIVEN:` | ABC |
| 7 → Right → 4 | Conditional expected | `COND EXPECT; JOINT,TARGET,GIVEN:` | ABC |
