import numpy as np

import pytest



import pandas as pd

import pandas._testing as tm



from pandas.io.sas.sasreader import read_sas



                                                                          



                                                                    

                            





def numeric_as_float(data):

    for v in data.columns:

        if data[v].dtype is np.dtype("int64"):

            data[v] = data[v].astype(np.float64)





class TestXport:

    @pytest.mark.slow

    def test1_basic(self, datapath):

                                                  



                         

        file01 = datapath("io", "sas", "data", "DEMO_G.xpt")

        data_csv = pd.read_csv(file01.replace(".xpt", ".csv"))

        numeric_as_float(data_csv)



                        

        data = read_sas(file01, format="xport")

        tm.assert_frame_equal(data, data_csv)

        num_rows = data.shape[0]



                                         

        with read_sas(file01, format="xport", iterator=True) as reader:

            data = reader.read(num_rows + 100)

        assert data.shape[0] == num_rows



                                                   

        with read_sas(file01, format="xport", iterator=True) as reader:

            data = reader.read(10)

        tm.assert_frame_equal(data, data_csv.iloc[0:10, :])



                                                        

        with read_sas(file01, format="xport", chunksize=10) as reader:

            data = reader.get_chunk()

        tm.assert_frame_equal(data, data_csv.iloc[0:10, :])



                           

        m = 0

        with read_sas(file01, format="xport", chunksize=100) as reader:

            for x in reader:

                m += x.shape[0]

        assert m == num_rows



                                               

        data = read_sas(file01)

        tm.assert_frame_equal(data, data_csv)



    def test1_index(self, datapath):

                                                              



                         

        file01 = datapath("io", "sas", "data", "DEMO_G.xpt")

        data_csv = pd.read_csv(file01.replace(".xpt", ".csv"))

        data_csv = data_csv.set_index("SEQN")

        numeric_as_float(data_csv)



                        

        data = read_sas(file01, index="SEQN", format="xport")

        tm.assert_frame_equal(data, data_csv, check_index_type=False)



                                                   

        with read_sas(file01, index="SEQN", format="xport", iterator=True) as reader:

            data = reader.read(10)

        tm.assert_frame_equal(data, data_csv.iloc[0:10, :], check_index_type=False)



                                                        

        with read_sas(file01, index="SEQN", format="xport", chunksize=10) as reader:

            data = reader.get_chunk()

        tm.assert_frame_equal(data, data_csv.iloc[0:10, :], check_index_type=False)



    def test1_incremental(self, datapath):

                                                               



        file01 = datapath("io", "sas", "data", "DEMO_G.xpt")

        data_csv = pd.read_csv(file01.replace(".xpt", ".csv"))

        data_csv = data_csv.set_index("SEQN")

        numeric_as_float(data_csv)



        with read_sas(file01, index="SEQN", chunksize=1000) as reader:

            all_data = list(reader)

        data = pd.concat(all_data, axis=0)



        tm.assert_frame_equal(data, data_csv, check_index_type=False)



    def test2(self, datapath):

                                



        file02 = datapath("io", "sas", "data", "SSHSV1_A.xpt")

                         

        data_csv = pd.read_csv(file02.replace(".xpt", ".csv"))

        numeric_as_float(data_csv)



        data = read_sas(file02)

        tm.assert_frame_equal(data, data_csv)



    def test2_binary(self, datapath):

                                                       



                         

        file02 = datapath("io", "sas", "data", "SSHSV1_A.xpt")

        data_csv = pd.read_csv(file02.replace(".xpt", ".csv"))

        numeric_as_float(data_csv)



        with open(file02, "rb") as fd:

                                                              

                                                    

            data = read_sas(fd, format="xport")



        tm.assert_frame_equal(data, data_csv)



    def test_multiple_types(self, datapath):

                                                                      



                         

        file03 = datapath("io", "sas", "data", "DRXFCD_G.xpt")

        data_csv = pd.read_csv(file03.replace(".xpt", ".csv"))



        data = read_sas(file03, encoding="utf-8")

        tm.assert_frame_equal(data, data_csv)



    def test_truncated_float_support(self, datapath):

                                                               

                                                                

                                                                



                  

        file04 = datapath("io", "sas", "data", "paxraw_d_short.xpt")

        data_csv = pd.read_csv(file04.replace(".xpt", ".csv"))



        data = read_sas(file04, format="xport")

        tm.assert_frame_equal(data.astype("int64"), data_csv)



    def test_cport_header_found_raises(self, datapath):

                                                                     

                                                        

                                                  

        msg = "Header record indicates a CPORT file, which is not readable."

        with pytest.raises(ValueError, match=msg):

            read_sas(datapath("io", "sas", "data", "DEMO_PUF.cpt"), format="xport")

