
import pandas as pd


def monthly_sales_analysis(df):

    sales = df[df["is_valid_sale"]].copy()

    monthly = (
        sales.groupby("year_month")
        .agg(
            revenue=("sales_amount", "sum"),
            orders=("invoice", "nunique"),
            quantity=("quantity", "sum")
        )
        .reset_index()
    )

    return monthly


def top_products_analysis(df, top_n=10):

    sales = df[df["is_valid_sale"]].copy()

    products = (
        sales.groupby("description")
        .agg(
            revenue=("sales_amount", "sum"),
            quantity=("quantity", "sum")
        )
        .sort_values("revenue", ascending=False)
        .head(top_n)
        .reset_index()
    )

    return products


def country_sales_analysis(df, top_n=10):

    sales = df[df["is_valid_sale"]].copy()

    countries = (
        sales.groupby("country")
        .agg(
            revenue=("sales_amount", "sum"),
            orders=("invoice", "nunique")
        )
        .sort_values("revenue", ascending=False)
        .head(top_n)
        .reset_index()
    )

    return countries


def monthly_order_analysis(df):

    sales = df[df["is_valid_sale"]].copy()

    return (
        sales.groupby("year_month")
        ["invoice"].nunique()
        .reset_index(name="orders")
    )
