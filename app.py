
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Analytics Dashboard")
st.caption("Your complete data analytics dashboard.")

# ---------------- SIDEBAR FILE UPLOAD ----------------

uploaded_file = st.sidebar.file_uploader(
    "Upload Dataset",
    type=["csv", "xlsx"]
)

# ---------------- DATASET HANDLING ----------------

if uploaded_file is not None:

    try:

        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        if df.empty:
            st.warning("The uploaded dataset is empty.")

        else:

            st.sidebar.success("File uploaded successfully")
            st.sidebar.caption(f"File: {uploaded_file.name}")

            # ---------------- COLUMN DETECTION ----------------

            numeric_df = df.select_dtypes(include="number")

            categorical_df = df.select_dtypes(
                include=["object", "string", "category"]
            )

            date_df = df.select_dtypes(include=["datetime"])

            # ---------------- COMMON KPI OVERVIEW ----------------

            st.subheader("KPI Overview")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Records", df.shape[0])

            with col2:
                st.metric(
                    "Missing Values",
                    df.isnull().sum().sum()
                )

            with col3:
                st.metric(
                    "Duplicated Rows",
                    df.duplicated().sum()
                )

            with col4:
                st.metric("Total Columns", df.shape[1])

            # ---------------- DATA TABS ----------------

            tab1, tab2, tab3, tab4 = st.tabs(
                ["DATA", "FILTERED DATA", "KPI", "CHARTS"]
            )

            # ---------------- TAB 1: DATA ----------------

            with tab1:

                with st.expander("Selected Dataset"):

                    select_dataset = st.radio(
                        "Select Dataset Mode",
                        ["Read Only", "Editable"],
                        key="dataset_mode"
                    )

                if select_dataset == "Read Only":

                    st.dataframe(
                        df,
                        use_container_width=True
                    )

                elif select_dataset == "Editable":

                    edited_df = st.data_editor(
                        df,
                        use_container_width=True
                    )

            # ---------------- TAB 2: FILTERED DATA ----------------

            with tab2:

                col1, col2 = st.columns(2)

                with col1:

                    with st.expander("Numerical Columns"):

                        selected_numeric = st.multiselect(
                            "Select Numerical Columns",
                            numeric_df.columns.tolist(),
                            key="filter_numeric"
                        )

                with col2:

                    with st.expander("Categorical Columns"):

                        selected_categorical = st.multiselect(
                            "Select Categorical Columns",
                            categorical_df.columns.tolist(),
                            key="filter_categorical"
                        )

                st.subheader("Filtered Data")

                filtered_columns = (
                    selected_categorical + selected_numeric
                )

                if filtered_columns:

                    st.dataframe(
                        df[filtered_columns],
                        use_container_width=True
                    )

                else:

                    st.info(
                        "Please select columns to display filtered data."
                    )

            # ---------------- TAB 3: KPI GENERATION ----------------

            with tab3:

                st.subheader("Select Columns for KPI")

                kpi_col1, kpi_col2 = st.columns([1, 2])

                with kpi_col1:

                    kpi_type = st.radio(
                        "Select Column Type",
                        ["Numerical", "Categorical"],
                        key="kpi_type"
                    )

                    if kpi_type == "Numerical":

                        selected_columns = st.multiselect(
                            "Select Numerical Columns",
                            numeric_df.columns.tolist(),
                            key="kpi_numeric"
                        )

                    else:

                        selected_columns = st.multiselect(
                            "Select Categorical Columns",
                            categorical_df.columns.tolist(),
                            key="kpi_categorical"
                        )

                with kpi_col2:

                    st.subheader("Generated KPIs:")

                    if selected_columns:

                        kpi_cols = st.columns(3)

                        for index, column in enumerate(selected_columns):

                            with kpi_cols[index % 3]:

                                with st.container(border=True):

                                    if kpi_type == "Numerical":

                                        st.metric(
                                            "Sum - " + column,
                                            df[column].sum()
                                        )

                                        st.metric(
                                            "Average - " + column,
                                            round(df[column].mean(), 2)
                                        )

                                        st.metric(
                                            "Minimum - " + column,
                                            df[column].min()
                                        )

                                        st.metric(
                                            "Maximum - " + column,
                                            df[column].max()
                                        )

                                    elif kpi_type == "Categorical":

                                        st.metric(
                                            "Unique - " + column,
                                            df[column].nunique()
                                        )

                                        mode_values = df[column].mode()

                                        if not mode_values.empty:

                                            st.metric(
                                                "Most Frequent - " + column,
                                                str(mode_values.iloc[0])
                                            )

                                        else:

                                            st.metric(
                                                "Most Frequent - " + column,
                                                "No Data"
                                            )

                    else:

                        st.info(
                            "Please select columns to generate KPIs."
                        )

            # ---------------- TAB 4: CHARTS ----------------

            with tab4:

                st.subheader("Data Visualization")

                chart_type = st.radio(
                    "Select Chart Type",
                    [
                        "Bar Chart",
                        "Line Chart",
                        "Pie Chart",
                        "Histogram",
                        "Scatter Plot",
                        "Box Plot"
                    ],
                    horizontal=True,
                    key="chart_type"
                )

                st.divider()

                # -------- BAR CHART --------

                if chart_type == "Bar Chart":

                    st.markdown("### Bar Chart")

                    chart_col1, chart_col2 = st.columns(2)

                    with chart_col1:

                        if categorical_df.empty:
                            st.warning("No categorical columns available.")
                            bar_x = None
                        else:
                            bar_x = st.selectbox(
                                "Select X-axis (Category)",
                                categorical_df.columns.tolist(),
                                key="bar_x"
                            )

                    with chart_col2:

                        if numeric_df.empty:
                            st.warning("No numerical columns available.")
                            bar_y = None
                        else:
                            bar_y = st.selectbox(
                                "Select Y-axis (Numerical)",
                                numeric_df.columns.tolist(),
                                key="bar_y"
                            )

                    if bar_x is not None and bar_y is not None:

                        fig = px.bar(
                            df,
                            x=bar_x,
                            y=bar_y,
                            title=f"{bar_y} by {bar_x}",
                            color=bar_x
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                # -------- LINE CHART --------

                elif chart_type == "Line Chart":

                    st.markdown("### Line Chart")

                    line_x_options = (
                        categorical_df.columns.tolist()
                        + date_df.columns.tolist()
                    )

                    chart_col1, chart_col2 = st.columns(2)

                    with chart_col1:

                        if not line_x_options:
                            st.warning("No category or date columns available.")
                            line_x = None
                        else:
                            line_x = st.selectbox(
                                "Select X-axis",
                                line_x_options,
                                key="line_x"
                            )

                    with chart_col2:

                        if numeric_df.empty:
                            st.warning("No numerical columns available.")
                            line_y = None
                        else:
                            line_y = st.selectbox(
                                "Select Y-axis",
                                numeric_df.columns.tolist(),
                                key="line_y"
                            )

                    if line_x is not None and line_y is not None:

                        fig = px.line(
                            df,
                            x=line_x,
                            y=line_y,
                            title=f"{line_y} Trend",
                            markers=True
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                # -------- PIE CHART --------

                elif chart_type == "Pie Chart":

                    st.markdown("### Pie Chart")

                    if categorical_df.empty:

                        st.warning("No categorical columns available.")

                    else:

                        pie_column = st.selectbox(
                            "Select Category",
                            categorical_df.columns.tolist(),
                            key="pie_column"
                        )

                        pie_data = (
                            df[pie_column]
                            .value_counts()
                            .reset_index()
                        )

                        pie_data.columns = ["Category", "Count"]

                        fig = px.pie(
                            pie_data,
                            names="Category",
                            values="Count",
                            title=f"Distribution of {pie_column}",
                            hole=0.35
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                # -------- HISTOGRAM --------

                elif chart_type == "Histogram":

                    st.markdown("### Histogram")

                    if numeric_df.empty:

                        st.warning("No numerical columns available.")

                    else:

                        histogram_column = st.selectbox(
                            "Select Numerical Column",
                            numeric_df.columns.tolist(),
                            key="histogram_column"
                        )

                        fig = px.histogram(
                            df,
                            x=histogram_column,
                            title=f"Distribution of {histogram_column}",
                            nbins=30
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                # -------- SCATTER PLOT --------

                elif chart_type == "Scatter Plot":

                    st.markdown("### Scatter Plot")

                    if len(numeric_df.columns) < 2:

                        st.warning(
                            "At least two numerical columns are required."
                        )

                    else:

                        chart_col1, chart_col2 = st.columns(2)

                        with chart_col1:

                            scatter_x = st.selectbox(
                                "Select X-axis",
                                numeric_df.columns.tolist(),
                                key="scatter_x"
                            )

                        with chart_col2:

                            scatter_y = st.selectbox(
                                "Select Y-axis",
                                numeric_df.columns.tolist(),
                                index=1,
                                key="scatter_y"
                            )

                        fig = px.scatter(
                            df,
                            x=scatter_x,
                            y=scatter_y,
                            title=f"{scatter_y} vs {scatter_x}"
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                # -------- BOX PLOT --------

                elif chart_type == "Box Plot":

                    st.markdown("### Box Plot")

                    if numeric_df.empty:

                        st.warning("No numerical columns available.")

                    else:

                        box_y = st.selectbox(
                            "Select Numerical Column",
                            numeric_df.columns.tolist(),
                            key="box_y"
                        )

                        box_x_options = [
                            "None"
                        ] + categorical_df.columns.tolist()

                        box_x = st.selectbox(
                            "Group By (Optional)",
                            box_x_options,
                            key="box_x"
                        )

                        if box_x == "None":

                            fig = px.box(
                                df,
                                y=box_y,
                                title=f"Distribution of {box_y}"
                            )

                        else:

                            fig = px.box(
                                df,
                                x=box_x,
                                y=box_y,
                                title=f"{box_y} by {box_x}"
                            )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

    except Exception as e:

        st.error(f"Something went wrong: {e}")

# ---------------- NO DATASET UPLOADED ----------------

else:

    st.info(
        "👋 Welcome! Please upload a CSV or Excel dataset "
        "from the sidebar to get started."
    )







# import streamlit as st
# import pandas as pd 
# st.set_page_config(
#     page_title="Analytics Dasboard",
#     page_icon="🍌",
#     layout="wide"
# )
# st.title('Analytics Dasboard')
# st.caption("Your complete e-commerce business performance at a glance.")
# st.subheader("KPI Overview")

       
# # st.sidebar.title("Navigation")
# # st.sidebar.divider()
# # page = st.sidebar.radio(
# #     'Select Page',
# #     ['Executive Overview','Sales Analytics','Customer Analytics','Product Analytics'
# #     ,'Geographic Analytics']
# # )



# uploaded_file = st.sidebar.file_uploader("Upload Dataset",
#                                          type = ['csv','xlsx']
#                                          )
# if uploaded_file is not None:
#     if uploaded_file.name.endswith(".csv"):
#         df= pd.read_csv(uploaded_file)

#     else:
#         df = pd.read_excel(uploaded_file)

#     st.sidebar.success("File uploaded successfully")
#     st.sidebar.caption(f"File:{uploaded_file.name}")

# else:
#     st.info("Welcome 👋 Welcome! Please upload a CSV or Excel dataset to get started.")

# col1, col2, col3,col4 = st.columns(4)
# with col1:
#     st.metric('Total Records',df.shape[0])

# with col2:
#     st.metric("Missing Values",df.isnull().sum().sum())

# with col3:
#     st.metric("Duplicated Rows",df.duplicated().sum())

# with col4:
#     st.metric("Total Columns",df.shape[1])



# tab1,tab2,tab3,tab4 = st.tabs(['DATA','FILTERED DATA','KPI','CHARTS'])

    
# with tab1:
#     with st.expander("Selected Dataset"):
#         select_dataset = st.radio("Selected Dataset",
#             ['Read Only','Editable']
#         )
#     if select_dataset =="Read Only":
#         st.dataframe(df,use_container_width=True)
            
#     elif select_dataset =="Editable":
#         edited_df = st.data_editor(
#             df, use_container_width =True
#         )
# with tab2:
#     col1, col2 = st.columns(2)
#     with col1:
#         numeric_df = df.select_dtypes(include = "number")
#         with st.expander("Numerical Columns"):
#             selected_numeric = st.multiselect(
#                 "Select Numerical Columns",
#                 numeric_df.columns.tolist()
#                    )

#     with col2:
#         categorical_df = df.select_dtypes(include=["object","str"])
#         with st.expander("Categorical Columns"):
#             selected_categorical = st.multiselect(
#               "Select Categorical Columns",
#               categorical_df.columns.tolist()
#              )
#     st.subheader("Filtered Data")
#     selected_columns = selected_categorical + selected_numeric
#     st.dataframe(df[selected_columns])

# with tab3:
#     st.subheader("Select Columns for KPI")
#     kpi_col1, kpi_col2 = st.columns([1,2])


#     with kpi_col1:
#         numeric_df = df.select_dtypes(include = 'number')
#         categorical_df = df.select_dtypes(include=['object', 'str'])
#         kpi_type = st.radio(
#             "Select Column Type",
#             ["Numerical","Categorical"]
#         )
#         if kpi_type == "Numerical":
#             selected_columns = st.multiselect(
#                 "Select Numerical Column",
#                 numeric_df.columns.tolist()
#             )

#         elif kpi_type=="Categorical":
#             selected_columns = st.multiselect(
#                 "Select Categorical Column",
#                 categorical_df.columns.tolist()
#             )

    
#     with kpi_col2:
#         st.subheader("Generated KPIs:")
#         if kpi_type=="Numerical":
#             kpi_cols = st.columns(3)
#             for index , column in enumerate(selected_columns):
#                 with kpi_cols[index % 3]:
#                     with st.container(border = True):
#                         st.metric("Sum - "+  column, df[column].sum())
#                         st.metric("Average - "+ column, df[column].mean())
#                         st.metric("Minimum - " + column, df[column].min())
#                         st.metric("Maximum - " + column, df[column].max())

#         elif kpi_type =="Categorical":
#             kpi_cols = st.columns(3)
#             for index, column in enumerate(selected_columns):
#                 with kpi_cols[index % 3]:
#                     with st.container(border = True):
#                         st.metric("Unique -"+column, df[column].nunique())
#                         st.metric("Most Frequent-"+column, df[column].mode()[0])



       


       


#     st.write("Select Page :",page) 

# if page =='Executive Overview':
#     st.header('Executive Overview')

# elif page =='Sales Analytics':
#     st.header('Sales Analytics')

# elif page == 'Customer Analytics':
#     st.header('Customer Analytics')

# elif page =='Product Analytics':
#     st.header('Product Analytics')

# elif page =='Geographic Analytics':
#     st.header('Geographic Analytics')




# with st.container(border =True):
#     st.subheader("Sales Performance")
#     col1,col2,col3,col4 = st.columns(4)

    
#     with col1:
#         with st.container(border = True, height = 150):
#             st.metric('Total Revenue','$0')

#     with col2:
#         with st.container(border = True, height = 150):
#             st.metric('Total Orders','0','-12%')

#     with col3:
#         with st.container(border = True, height = 150 ):
#             st.metric('Total Customers','0','+12%')

#     with col4:
#         with st.container(border= True, height = 150 ):
#             st.metric('Average Order Value','$0')




# st.line_chart(x="Months", y="Monthly Revenue", data=uploaded_file)

# st.subheader("Monthly Order Volume")

# st.line_chart(
#     x="Months",
#     y="Total Orders",
#     data=uploaded_file
# )

# from datetime import date, timedelta 

# end_date = date.today()
# start_date = end_date - timedelta(days=30)

# selected_dates = st.date_input(
#     "Select Date Range",
#     value = (start_date, end_date)
# )


# st.multiselect("Select Order Status",
#                ['Delivered','Shipped','Cancelled','Processing']
# )


