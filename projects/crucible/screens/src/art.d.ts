/* The builder turns a picture into its address. */
declare module "*.webp" {
  const address: string;
  export default address;
}
/* The builder reads many files at once. */
interface ImportMeta {
  glob(pattern: string, options: { eager: true; import: "default" }): Record<string, string>;
}
