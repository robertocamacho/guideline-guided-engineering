import type { Weekday } from "../api/types";

/** Every user-facing string of the UI. One file per language implements this interface. */
export interface Messages {
  appTitle: string;
  rooms: {
    heading: string;
    columnId: string;
    columnName: string;
    columnCapacity: string;
    none: string;
    idLabel: string;
    nameLabel: string;
    capacityLabel: string;
    register: string;
    registered: (name: string) => string;
  };
  find: {
    heading: string;
    dateLabel: string;
    startLabel: string;
    endLabel: string;
    attendeesLabel: string;
    submit: string;
    resultsCaption: string;
    columnRoom: string;
    columnCapacity: string;
    columnActions: string;
    book: string;
    bookNamed: (roomName: string) => string;
    none: string;
    bookingHeading: (roomName: string) => string;
    titleLabel: string;
    confirm: string;
    booked: (
      roomName: string,
      date: string,
      start: string,
      end: string,
    ) => string;
  };
  reservations: {
    heading: string;
    dateLabel: string;
    show: string;
    caption: string;
    columnRoom: string;
    columnStart: string;
    columnEnd: string;
    columnTitle: string;
    columnAttendees: string;
    columnStatus: string;
    columnActions: string;
    cancel: string;
    cancelNamed: (title: string) => string;
    none: (date: string) => string;
    cancelled: (title: string) => string;
    reschedule: string;
    rescheduleNamed: (title: string) => string;
    rescheduleHeading: (title: string) => string;
    newDateLabel: string;
    newStartLabel: string;
    newEndLabel: string;
    confirmReschedule: string;
    rescheduled: (
      title: string,
      date: string,
      start: string,
      end: string,
    ) => string;
  };
  schedule: {
    heading: string;
    roomLabel: string;
    show: string;
    caption: string;
    columnWeekday: string;
    columnOpening: string;
    closed: string;
    weekdays: Record<Weekday, string>;
    exceptionDateLabel: string;
    exceptionOpeningLabel: string;
    exceptionOpeningHint: string;
    saveException: string;
    exceptionSaved: (date: string, closed: boolean) => string;
  };
  feedback: {
    loading: string;
    networkError: string;
    unexpectedResponse: string;
    unexpectedError: string;
  };
  formats: {
    datePlaceholder: string;
    timePlaceholder: string;
  };
}
