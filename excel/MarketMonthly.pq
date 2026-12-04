// In Excel Power Query, create a text parameter named FredCsvPath.
// Point it to data/market_daily.csv, then create a blank query and paste this script.
let
    Raw = Csv.Document(File.Contents(FredCsvPath), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Header = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),
    Columns = Table.SelectColumns(Header, {"observation_date", "DCOILWTICO", "DHHNGSP", "DGS10"}),
    Renamed = Table.RenameColumns(Columns, {{"observation_date","Date"}, {"DCOILWTICO","WTI"}, {"DHHNGSP","HenryHub"}, {"DGS10","Treasury10Y"}}),
    Numeric = (value as nullable text) as nullable number => if value = null or value = "" or value = "." then null else Number.FromText(value, "en-US"),
    Typed = Table.TransformColumns(Renamed, {
        {"Date", each Date.FromText(_, [Format="yyyy-MM-dd", Culture="en-US"]), type date},
        {"WTI", Numeric, type nullable number}, {"HenryHub", Numeric, type nullable number},
        {"Treasury10Y", Numeric, type nullable number}}),
    Window = Table.SelectRows(Typed, each [Date] >= #date(2020,1,1) and [Date] <= #date(2024,12,31)),
    Checked = if Table.RowCount(Window) <> Table.RowCount(Table.Distinct(Window, {"Date"}))
              then error "Duplicate observation date in FRED snapshot." else Window,
    Months = Table.AddColumn(Checked, "Month", each Date.StartOfMonth([Date]), type date),
    AverageOrNull = (values as list) as nullable number => let good = List.RemoveNulls(values) in
                     if List.IsEmpty(good) then null else List.Average(good),
    Monthly = Table.Group(Months, {"Month"}, {
        {"WTI", each AverageOrNull([WTI]), type nullable number},
        {"Henry Hub", each AverageOrNull([HenryHub]), type nullable number},
        {"Treasury 10Y", each AverageOrNull([Treasury10Y]), type nullable number},
        {"WTI observations", each List.NonNullCount([WTI]), Int64.Type},
        {"Henry Hub observations", each List.NonNullCount([HenryHub]), Int64.Type},
        {"Treasury observations", each List.NonNullCount([Treasury10Y]), Int64.Type}}),
    Sorted = Table.Sort(Monthly, {{"Month", Order.Ascending}})
in
    Sorted
