import pandas as pd
import matplotlib.pyplot as plt                                                         
from sqlalchemy import create_engine                                          

def get_engine():
    return create_engine("mysql+pymysql://root:obed@localhost:3306/supply_chain")
con= get_engine()
print(con)                                           

pd.set_option("display.max_columns",None)                                                  
tables=pd.read_sql("show tables",con)

for table in tables.iloc[:,0]:

    print("\n==========================")
    print("table:",table)
    

    try:                                                        
        df=pd.read_sql(f"select * from {table} limit 2",con)
        print(df)
        print("\n------------------------")
    except Exception as e:                                               
        print("error:",e)

#KPi's
        
def get_total_shipments(con):
    query="select count(*) as total_shipment from shipment_new"    
    return pd.read_sql(query,con)

def get_total_products(con):
    query="select count(*) as total_product from product"
    return pd.read_sql(query,con)

def get_total_suppliers(con):
    query="select count(*) as total_suppliers from supplier"
    return pd.read_sql(query,con)

def get_total_warehouses(con):
    query="select count(*) as total_warehouses from warehouse"
    return pd.read_sql(query,con)

def get_total_profit(con):
    query="""select (p.selling_price-p.unit_cost)*sh.quantity as profit from product p
            join shipment_new sh on p.product_id=sh.product_id """
    return pd.read_sql(query,con)

#analyze..

def get_profit_by_region(con):
    query="""select w.region as regions,sum((p.selling_price-p.unit_cost)*sh.quantity)as profit from warehouse w
             join shipment_new sh on w.warehouse_id=sh.warehouse_id
             join product p on p.product_id=sh.product_id group by regions order by profit desc limit 5"""
    return pd.read_sql(query,con)

def get_delivered(con):
    query="""select w.region as regions,count(sh.status)as counts from warehouse w join shipment_new sh
             on w.warehouse_id=sh.warehouse_id where sh.status='delivered' group by w.region order by counts desc limit 5"""
    return pd.read_sql(query,con)

def get_region_cost(con):
    query="""select w.region as regions,sum(sh.shipping_cost)as costs from warehouse w join shipment_new sh on w.warehouse_id=sh.warehouse_id
             group by w.region order by costs asc limit 5"""
    return pd.read_sql(query,con)

def get_profitable_categories(con):
    query="""
             select p.category as categories,round(sum((p.selling_price-p.unit_cost)*sh.quantity)*100/sum(sum((p.selling_price-p.unit_cost)*sh.quantity))over(),2)as profit from product p join shipment_new sh
             on p.product_id=sh.product_id  group by p.category order by  profit desc """
    return pd.read_sql(query,con)
s=get_profitable_categories(con)
print(s)

def get_category_profit_year(con):
    query="""select * from (select categories,years,rank() over(partition by years order by profit asc)as rnk from
             ( select p.category as categories,year(sh.shipment_date)as years,sum((p.selling_price-p.unit_cost)*sh.quantity)as profit
              from product p join shipment_new sh on p.product_id=sh.product_id  group by years ,p.category) d )v where rnk=1
              """
    return pd.read_sql(query,con)


def get_profitable_brands(con):
    query="""select p.brand as brands,sum((p.selling_price-p.unit_cost)*sh.quantity)as revenue from product p join shipment_new sh on p.product_id=sh.product_id
             group by p.brand having revenue >0  order by revenue desc limit 5"""
    return pd.read_sql(query,con)


def get_profitable_products(con):
    query="""select p.product_name as products,sum((p.selling_price-p.unit_cost)*sh.quantity) as revenue from product p join shipment_new sh
             on p.product_id=sh.product_id group by p.product_name having revenue >0 
             order by revenue desc limit 5"""
    return pd.read_sql(query,con)


def get_top_suppliers(con):
    query="""select s.supplier_name as suppliers,sum((p.selling_price-p.unit_cost)*sh.quantity)as score
             from supplier s join shipment_new sh on
             s.supplier_id=sh.supplier_id join product p on p.product_id=sh.product_id
             group by s.supplier_name having score >0 order by score desc limit 5"""
    return pd.read_sql(query,con)

def get_profitable_year(con):
    query="""select year(sh.shipment_date)as years,sum((p.selling_price-p.unit_cost)*sh.quantity) as revenue from shipment_new sh
             join product p on p.product_id=sh.product_id group by years having revenue >0 order by revenue desc """
    return pd.read_sql(query,con)

def get_cost_over_profit(con):
    query="""select p.product_name,sum((p.selling_price-p.unit_cost)*sh.quantity) as profit,sum(sh.total_cost)as cost
             from product p join shipment_new sh on p.product_id=sh.product_id group by p.product_name
             having profit>0 and profit < cost order by cost desc limit 5"""
    return pd.read_sql(query,con)


def get_top_countries(con):
    query="""select *,rank() over(order by revenue desc) as top_countries,
             rank() over(order by revenue asc) as low_countries from
             (select s.country as countries,sum((p.selling_price-p.unit_cost)*sh.quantity) as revenue
              from supplier s join shipment_new sh
             on s.supplier_id=sh.supplier_id join product p on p.product_id=sh.product_id
             group by s.country)t where revenue > 0 """
    return pd.read_sql(query,con)


def get_brand_pro_percentage(con):
    query="""select year(sh.shipment_date)as year,p.category ,round(sum((p.selling_price-p.unit_cost)*sh.quantity)*100
             /sum(sum((p.selling_price-p.unit_cost)*sh.quantity)) over(),2)as percentage from product p join shipment_new sh on p.product_id=sh.product_id
             join supplier s on s.supplier_id=sh.supplier_id group by year,p.category order by percentage asc"""
    return pd.read_sql(query,con)

def warehouse_utuilty(con):
    query="""select w.warehouse_name as warehouses,sum(sh.quantity)as total_processed,max(w.capacity)as capacity,round(sum(sh.quantity)*1.0/max( w.capacity),2) as throughput
             from warehouse w join shipment_new sh on w.warehouse_id=sh.warehouse_id group by w.warehouse_name order by throughput asc,
             capacity desc,total_processed desc """
    return pd.read_sql(query,con)

def get_status_percentage(con):
    query="""select p.category as categories,s.country,sum((p.selling_price-p.unit_cost)*sh.quantity)as profit from product p join shipment_new sh on
             p.product_id=sh.product_id join supplier s on s.supplier_id=sh.supplier_id group by p.category,s.country having profit>0 order by profit desc"""
    return pd.read_sql(query,con)

def get_Mom_sales(con):
    query="""with ye as(select year(shipment_date)as years,sum(quantity)as quantity from shipment group by year(shipment_date))
             select years,quantity,lag(quantity) over (order by years)as prev_yearq,round(lag(quantity)over(order by years)/lag(quantity) over(order by
             years)*100.1)as perc from ye"""
    return pd.read_sql(query,con)



def main():
    con= get_engine()
    queries={"total_shipments":get_total_shipments,
             "total_products":get_total_products,
             "total_suppliers":get_total_suppliers,
             "total_profit":get_total_profit,
             "total_warehouses":get_total_warehouses,
             "region_profit":get_profit_by_region,
             "region_cost":get_region_cost,
             "delivered_region":get_delivered,
             "profitable_category":get_profitable_categories,
             "category_y_pro":get_category_profit_year,
             "profitable_brands":get_profitable_brands,
             "profitable_products":get_profitable_products,
             "top_suppliers":get_top_suppliers,
             "profitable_year":get_profitable_year,
             "top_countries":get_top_countries}

    for dataset_name,query_function in queries.items():
        

        try:
            print(f"\n Generating {dataset_name}")

            df=query_function(con)

            df.to_csv(f"{dataset_name}.csv",index=False)

        except Exception as error:
            print(f"error in :{dataset_name}:{error}")
   
if __name__=="__main__":
 main()
        




































