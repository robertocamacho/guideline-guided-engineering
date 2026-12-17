import type { FormEvent } from "react";
import type { AvailabilityQuery } from "../api/types";
import { messages } from "../i18n";
import { Field } from "./Field";

interface AvailabilityFormProps {
  query: AvailabilityQuery;
  onChange: (query: AvailabilityQuery) => void;
  onSubmit: (event: FormEvent) => void;
}

export function AvailabilityForm({
  query,
  onChange,
  onSubmit,
}: AvailabilityFormProps) {
  const t = messages.find;
  const { datePlaceholder, timePlaceholder } = messages.formats;
  return (
    <form onSubmit={onSubmit}>
      <Field
        label={t.dateLabel}
        value={query.date}
        placeholder={datePlaceholder}
        onChange={(date) => onChange({ ...query, date })}
      />
      <Field
        label={t.startLabel}
        value={query.start}
        placeholder={timePlaceholder}
        onChange={(start) => onChange({ ...query, start })}
      />
      <Field
        label={t.endLabel}
        value={query.end}
        placeholder={timePlaceholder}
        onChange={(end) => onChange({ ...query, end })}
      />
      <Field
        label={t.attendeesLabel}
        value={query.attendees}
        inputMode="numeric"
        onChange={(attendees) => onChange({ ...query, attendees })}
      />
      <button type="submit">{t.submit}</button>
    </form>
  );
}
