const format = new Intl.DateTimeFormat("en-IN", { dateStyle: "medium", timeStyle: "short" });

export const formatTime = (value: string) => format.format(new Date(value));
