# Findings from AppAnalyzer AI

1. IfError(ClearCollect(...), Clear(...)) always fails in Power Apps Studio with "Expecting a Table value". Wrap every ClearCollect inside IfError in !IsEmpty().
2. cmbStatus.DefaultSelectedItems = Filter(Choices([@AuditLog].Status), false) causes the App checker warning "This predicate is a literal value and doesn't reference the input table". Use Blank() instead.
3. Choices([@AuditLog].Status) makes a network call to SharePoint every time it is evaluated. Cache every Choices() list in App.OnStart for speed.
4. Faster OnVisible, paste this:

       ClearCollect(colVehicles, SortByColumns(Filter(Vehicle_Master_CLEANED, Active = true), "SortOrder", SortOrder.Ascending));
       ClearCollect(colLog, Filter(AuditLog, Lower(AssigneeEmail) = Lower(User().Email)))
