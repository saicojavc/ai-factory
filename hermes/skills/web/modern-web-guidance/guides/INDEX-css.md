# Índice · css

- `css/animate-to-intrinsic-sizes.md` — **Animate to Intrinsic Sizes**: Animating elements to dynamic sizes like `block-size: auto` or `inline-size: max-content` has historically required JavaScript or 
- `css/atrule-support-conditionals.md` — **Conditionally Apply CSS Based on At-Rule Support**: Use `@supports at-rule(@<at-rule name>) {…}` to conditionally apply certain CSS rules or declarations only if a certain at-rule is
- `css/calculate-with-intrinsic-sizes.md` — **Calculate With Intrinsic Sizes**: `calc-size()` is a CSS function for performing mathematical operations on intrinsic sizing keywords like `auto`, `min-content`, an
- `css/child-state-based-styling.md` — **Child State Based Styling**: Historically, CSS selectors could only traverse downwards—you could style a child based on its parent, but not a parent based on i
- `css/content-based-styling.md` — **Content Based Styling**: Historically, applying different layouts to a component based on its content required either JavaScript or conditional logic in yo
- `css/css-layout.md` — **CSS Layouts and Responsive Design**: 1. [1 Fundamentals](#1-fundamentals)
- `css/css.md` — **CSS: Modern Architecture**: These guidelines provide a high-density reference for writing maintainable and standard-compliant CSS.
- `css/design-token-reactivity.md` — **Design Token Reactivity**: Often an author will need to make contextual changes to the design of a component. Historically authors would need to use selector
- `css/dynamic-sibling-styling.md` — **Styling siblings based on count and index**: Historically, applying unique styles to each sibling in a list required complex `:nth-child` loops or JavaScript to inject inline 
- `css/fluid-scaling.md` — **Fluid Scaling**: Fluid scaling allows components to adjust their internal proportions (like font sizes and spacing) based on their current dimensio
- `css/individual-transform-properties.md` — **Individual Transform Properties**: The `transform` property allows you to apply multiple transformations in a specified order, but any changes to a single transforma
- `css/overflow-clipping-control.md` — **Overflow Clipping Control**: While `overflow: hidden` is a "blunt instrument" that almost always clips content strictly at the padding-box, `overflow: clip` co
- `css/reduce-style-repetition.md` — **Reduce Style Repetition with CSS Functions**: Maintaining large stylesheets often leads to repetitive logic, especially when dealing with design system tokens like gradients or
- `css/responsive-design.md` — **Responsive design**: - Use `@container` queries to create component-driven responsive layouts that adapt to their parent container's size rather than t
- `css/selector-atrule-combinations.md` — **Selector & @-rule Combinations**: We often need to combine filtering criteria of different types, e.g. selectors + media queries, media queries + container queries,
- `css/size-aware-styling.md` — **Size Aware Styling**: Size-aware styling allows components to change their layout or appearance based on the space available to them, rather than the si
- `css/style-parent-with-has.md` — **Style a Form Group When a Field Is Invalid with :has()**: Often, an error state requires styling elements *outside* the input itself—for example, changing the color of a parent `fieldset` 
- `css/usage-aware-component-variations.md` — **Semantic Component Adaptation**: Use style queries (`@container style()`) to trigger contextual variations without hardcoding what produces or reacts to each conte
