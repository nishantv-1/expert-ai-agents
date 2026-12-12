module.exports = [
  {
    files: ["**/*.cjs"],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: "commonjs",
      globals: { URL: "readonly", process: "readonly" },
    },
    rules: { "no-unused-vars": "error", "no-undef": "error", eqeqeq: "error" },
  },
];
