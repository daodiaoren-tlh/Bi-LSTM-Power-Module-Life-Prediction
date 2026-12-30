entity lstm_accelerator is
    port (
        clk : in std_logic;
        reset : in std_logic;
        data_in : in std_logic_vector(31 downto 0);
        prediction_out : out std_logic_vector(31 downto 0)
    );
end entity;

architecture Behavioral of lstm_accelerator is
begin
    -- LSTM计算逻辑实现
end Behavioral;