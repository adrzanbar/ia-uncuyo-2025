# TP7B — Parte III: Árbol de decisión ID3 (AIMA)

## Resultados sobre `tennis.csv`

Ganancias de información:

| Atributo   | Ganancia |
|------------|---------:|
| **outlook**| **0,2467** |
| humidity   | 0,1518 |
| windy      | 0,0481 |
| temp       | 0,0292 |

Árbol aprendido:

```
[outlook]
  = overcast:
    -> yes
  = rainy:
    [windy]
      = false:
        -> yes
      = true:
        -> no
  = sunny:
    [humidity]
      = high:
        -> no
      = normal:
        -> yes
```

Accuracy: $14/14 = 1{,}0000$.

## 2) Estrategias para datos de tipo real

AIMA, §18.3.6 "Broadening the applicability of decision trees" (pp. 706–707):

> **Continuous and integer-valued input attributes:** Continuous or integer-valued attributes such as Height and Weight, have an infinite set of possible values. Rather than generate infinitely many branches, decision-tree learning algorithms typically find the split point that gives the highest information gain. For example, at a given node in the tree, it might be the case that testing on $\text{Weight} > 160$ gives the most information. Efficient methods exist for finding good split points: start by sorting the values of the attribute, and then consider only split points that are between two examples in sorted order that have different classifications, while keeping track of the running totals of positive and negative examples on each side of the split point. Splitting is the most expensive part of real-world decision tree learning applications.

> **Continuous-valued output attributes:** If we are trying to predict a numerical output value, such as the price of an apartment, then we need a regression tree rather than a classification tree. A regression tree has at each leaf a linear function of some subset of numerical attributes, rather than a single value. For example, the branch for two-bedroom apartments might end with a linear function of square footage, number of bathrooms, and average income for the neighborhood. The learning algorithm must decide when to stop splitting and begin applying linear regression (see Section 18.6) over the attributes.

§18.6 "Regression and Classification with Linear Models" (pp. 717–720):

> Now it is time to move on from decision trees and lists to a different hypothesis space, one that has been used for hundred of years: the class of linear functions of continuous-valued inputs. We'll start with the simplest case: regression with a univariate linear function, otherwise known as "fitting a straight line." Section 18.6.2 covers the multivariate case. Sections 18.6.3 and 18.6.4 show how to turn linear functions into classifiers by applying hard and soft thresholds.

> **18.6.1 Univariate linear regression.** A univariate linear function (a straight line) with input $x$ and output $y$ has the form $y = w_1 x + w_0$, where $w_0$ and $w_1$ are real-valued coefficients to be learned. [...] The task of finding the $h_{\mathbf{w}}$ that best fits these data is called linear regression. To fit a line to the data, all we have to do is find the values of the weights $[w_0, w_1]$ that minimize the empirical loss. It is traditional (going back to Gauss) to use the squared loss function, $L_2$, summed over all the training examples:
>
> $$\text{Loss}(h_{\mathbf{w}}) = \sum_j L_2\bigl(y_j, h_{\mathbf{w}}(x_j)\bigr) = \sum_j \bigl(y_j - h_{\mathbf{w}}(x_j)\bigr)^2 = \sum_j \bigl(y_j - (w_1 x_j + w_0)\bigr)^2.$$

> **18.6.2 Multivariate linear regression.** We can easily extend to multivariate linear regression problems, in which each example $x_j$ is an $n$-element vector. Our hypothesis space is the set of functions of the form
>
> $$h_{\mathbf{w}}(x_j) = w_0 + w_1 x_{j,1} + \cdots + w_n x_{j,n} = w_0 + \sum_i w_i x_{j,i}.$$
