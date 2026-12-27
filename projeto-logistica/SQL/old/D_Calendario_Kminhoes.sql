/*Query puxa 2 variáveis: 
uma amarrada a primeira data de pedido da empresa
Outra amarrada a maior data entre as datas de entrega, previsão entrega e pedido
*/

declare @DataInicio date, @DataFim date;

select
    @DataInicio = min(data_pedido),
    @DataFim = eomonth(max(coalesce(data_real_entrega, data_prevista_entrega, data_pedido)))
from
    f_pedidos


select * from d_calendario
where data_calendario between @DataInicio and @DataFim
