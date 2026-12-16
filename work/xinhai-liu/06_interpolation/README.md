# 06 | Does interpolation reduce the trial count?

[Figure requirements](../../../prompts/06_interpolation.md)

- [x] Pair each baseline GP-LCB run with an interpolation run using the same condition and starting triple.
- [x] Before trial 4, linearly interpolate at half-grid points within the range of the three measured powers. Give virtual observations less weight and keep them fixed thereafter.
- [x] Exclude virtual observations from trial counts, hits, and recommendations.
- [x] Plot one example path. For each condition, count faster, tied, and slower runs and verify that the counts sum to the number of starting triples.

[Draft results and reproduction steps](../04_algorithms/README.md)
