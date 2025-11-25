from django.db import models

class Department(models.Model):
    Dname = models.CharField(max_length=15, unique=True)
    Dnumber = models.IntegerField(primary_key=True)
    Mgr_ssn = models.CharField(max_length=9, default='888665555')
    Mgr_start_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.Dname


class Employee(models.Model):
    Fname = models.CharField(max_length=15)
    Minit = models.CharField(max_length=1, null=True, blank=True)
    Lname = models.CharField(max_length=15)
    Ssn = models.CharField(max_length=9, primary_key=True)
    Bdate = models.DateField(null=True, blank=True)
    Address = models.CharField(max_length=30, null=True, blank=True)
    Sex = models.CharField(max_length=1, null=True, blank=True)
    Salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Super_ssn = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL, related_name='subordinates'
    )
    Dno = models.ForeignKey(
        Department, default=1, on_delete=models.SET_DEFAULT, related_name='employees'
    )

    def __str__(self):
        return f"{self.Fname} {self.Lname}"


class DeptLocation(models.Model):
    Dnumber = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='locations')
    Dlocation = models.CharField(max_length=15)

    class Meta:
        unique_together = ('Dnumber', 'Dlocation')

    def __str__(self):
        return f"{self.Dlocation} - {self.Dnumber.Dname}"


class Project(models.Model):
    Pname = models.CharField(max_length=15, unique=True)
    Pnumber = models.IntegerField(primary_key=True)
    Plocation = models.CharField(max_length=15, null=True, blank=True)
    Dnum = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='projects')

    def __str__(self):
        return self.Pname


class WorksOn(models.Model):
    Essn = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='works_on')
    Pno = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='works_on')
    Hours = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)

    class Meta:
        unique_together = ('Essn', 'Pno')

    def __str__(self):
        return f"{self.Essn} works on {self.Pno} for {self.Hours} hours"


class Dependent(models.Model):
    Essn = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='dependents')
    Dependent_name = models.CharField(max_length=15)
    Sex = models.CharField(max_length=1, null=True, blank=True)
    Bdate = models.DateField(null=True, blank=True)
    Relationship = models.CharField(max_length=8, null=True, blank=True)

    class Meta:
        unique_together = ('Essn', 'Dependent_name')

    def __str__(self):
        return f"{self.Dependent_name} ({self.Relationship})"
