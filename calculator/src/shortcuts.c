#include "shortcuts.h"
#include <string.h>
#define COUNT(a) (sizeof(a)/sizeof((a)[0]))
#define N(label,prompt) {label,prompt,true}
#define T(label,prompt) {label,prompt,false}
static const shortcut_t descriptive[] = {
    N("Mean", "MEAN DATA: "),
    N("Median", "MEDIAN DATA: "),
    N("IQR/quartiles", "IQR Q1 Q3; DATA: "),
    N("Std dev (sample)", "SAMPLE STD DEV; DATA: "),
    N("Std dev (population)", "POPULATION STD DEV; DATA: "),
    N("Histogram", "HISTOGRAM; DATA OR BINS: "),
    N("Boxplot", "BOXPLOT; DATA: "),
    N("Full summary", "MEAN MEDIAN IQR SD; DATA: "),
};
static const shortcut_t counting[] = {
    T("Basic prob rules", "BASIC PROBABILITY; GIVEN AND EVENT: "),
    N("Permutations nPr", "PERMUTATION; N,R: "),
    N("Combinations nCr", "COMBINATION; N,R: "),
    N("Multinomial coeff", "MULTINOM COEFFICIENT; N,COUNTS: "),
    N("Complement", "COMPLEMENT; P(A): "),
    N("Inclusion-exclusion", "INCLUSION EXCLUSION; P(A),P(B),P(A AND B): "),
    N("Conditional prob", "CONDITIONAL P(A|B); P(A AND B),P(B): "),
    N("Total probability", "TOTAL PROB; PRIOR,LIKELIHOOD PAIRS: "),
    T("Bayes theorem", "BAYES; PRIOR,LIKELIHOOD PAIRS,TARGET: "),
};
static const shortcut_t fundamentals[] = {
    N("Independence", "INDEP CHECK; P(A),P(B),P(A AND B): "),
    T("Mutual independence", "MUTUAL INDEP; EVENTS AND JOINT PROBS: "),
    T("System reliability", "SYS RELIABILITY; SERIES/PARALLEL,PROBS: "),
    T("RV type", "DISCRETE OR CONTINUOUS RV; DESCRIPTION: "),
    T("PMF", "PMF; X:P PAIRS OR FORMULA,EVENT: "),
    T("Discrete CDF", "DISCRETE CDF; X:P PAIRS,X: "),
    N("Bernoulli", "BERNOULLI; P,EVENT: "),
    N("Geometric", "GEOMETRIC; P,EVENT (TRIALS): "),
};
static const shortcut_t discrete[] = {
    N("Expected value", "EXPECTED VALUE; X:P PAIRS: "),
    N("Variance", "VARIANCE; X:P PAIRS: "),
    T("LOTUS", "LOTUS; X:P PAIRS,G(X): "),
    N("Binomial", "BINOMIAL; N,P,EVENT: "),
    N("Hypergeometric", "HYPERGEOMETRIC; POP,K,DRAWS,EVENT: "),
    N("Negative binomial", "NEG BINOM; R,P,EVENT (TRIALS): "),
    N("Poisson", "POISSON; LAMBDA,EVENT: "),
    N("Poisson binom approx", "POISSON APPROX BINOMIAL; N,P,EVENT: "),
    N("Poisson additivity", "POISSON ADD; LAMBDAS,EVENT: "),
};
static const shortcut_t normal[] = {
    N("Standard normal", "STANDARD NORMAL; Z EVENT: "),
    N("Normal probability", "NORMAL; MU,SD,EVENT: "),
    N("Z score", "Z SCORE; X,MU,SD: "),
    N("Empirical rule", "EMPIRICAL RULE; MU,SD,INTERVAL: "),
    N("Linear combination", "LINEAR COMBO; COEFFS,MEANS,SDS,CORR: "),
    N("Q-Q plot", "NORMAL QQ PLOT; DATA: "),
    N("Normal binom approx", "NORMAL APPROX BINOMIAL; N,P,EVENT: "),
};
static const shortcut_t continuous[] = {
    T("PDF probability", "PDF; F(X),SUPPORT,EVENT: "),
    N("Continuous uniform", "CONT UNIFORM; A,B,EVENT: "),
    T("Continuous CDF", "CONT CDF; F(X),SUPPORT,X: "),
    T("Percentile", "PERCENTILE; PDF/CDF,SUPPORT,P: "),
    T("Continuous mean", "CONT EXPECTED; F(X),SUPPORT: "),
    T("Continuous variance", "CONT VAR; F(X),SUPPORT: "),
    T("Independent cont RVs", "INDEP CONT RV; DISTRIBUTIONS,EVENT: "),
    N("Exponential", "EXPONENTIAL; RATE,EVENT: "),
    N("Gamma", "GAMMA; SHAPE,RATE,EVENT: "),
    N("Weibull", "WEIBULL; SHAPE,SCALE,EVENT: "),
};
static const shortcut_t joint[] = {
    T("Joint PMF", "JOINT PMF; TABLE,EVENT: "),
    T("Joint PDF", "JOINT PDF; F(X,Y),SUPPORT,EVENT: "),
    T("Double integral", "DOUBLE INTEGRAL; F(X,Y),BOUNDS: "),
    T("Marginal PMF", "MARGINAL PMF; JOINT TABLE,TARGET: "),
    T("Marginal PDF", "MARGINAL PDF; DENSITY,SUPPORT,TARGET: "),
    T("Joint independence", "JOINT INDEP; TABLE/DENSITY,SUPPORT: "),
    N("Multinomial dist", "MULTINOM DIST; N,PROBS,COUNTS: "),
    T("Conditional PMF", "COND PMF; TABLE,TARGET,GIVEN: "),
    T("Conditional PDF", "COND PDF; DENSITY,SUPPORT,TARGET,GIVEN: "),
    T("Conditional prob", "COND PROB; JOINT,TARGET,GIVEN: "),
    T("Conditional expected", "COND EXPECT; JOINT,TARGET,GIVEN: "),
};
const shortcut_group_t shortcut_groups[] = {
    {"Descriptive",descriptive,COUNT(descriptive)},
    {"Counting & rules",counting,COUNT(counting)},
    {"Indep & random vars",fundamentals,COUNT(fundamentals)},
    {"Discrete & moments",discrete,COUNT(discrete)},
    {"Normal distribution",normal,COUNT(normal)},
    {"Continuous",continuous,COUNT(continuous)},
    {"Joint distributions",joint,COUNT(joint)},
};
const size_t shortcut_group_count = COUNT(shortcut_groups);

bool insert_prompt(char text[MAX_PROMPT+1], size_t *len, size_t *cursor, const char *piece) {
    size_t count=strlen(piece);
    if(*len>MAX_PROMPT || *cursor>*len || count>MAX_PROMPT-*len) return false;
    memmove(text+*cursor+count,text+*cursor,*len-*cursor+1);
    memcpy(text+*cursor,piece,count);
    *cursor+=count; *len+=count;
    return true;
}
bool erase_before(char text[MAX_PROMPT+1], size_t *len, size_t *cursor) {
    if (!*cursor || *cursor>*len || *len>MAX_PROMPT) return false;
    memmove(text+*cursor-1,text+*cursor,*len-*cursor+1);
    --*len; --*cursor;
    return true;
}
