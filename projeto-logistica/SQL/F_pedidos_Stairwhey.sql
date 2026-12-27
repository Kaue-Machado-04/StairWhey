create or alter view vw_pedidos_clima as
  
select  
 f_pedidos.id_pedido,  
 f_pedidos.data_pedido,  
 f_pedidos.data_prevista_entrega,  
 f_pedidos.data_real_entrega,  
 f_pedidos.cidade,  
 f_pedidos.estado,  
 f_pedidos.transportadora,  
 f_pedidos.valor_frete,  
 f_pedidos.valor_pedido,  
  case  
  when data_real_entrega <= data_prevista_entrega and  
  status_entrega in ('Entregue', 'Atrasado') then 'Entregue'  
  when data_real_entrega > data_prevista_entrega and  
  status_entrega in ('Entregue', 'Atrasado') then 'Atrasado'  
  
 else status_entrega  
 end as 'status_entrega',  
 d_clima.temperatura_max,  
 d_clima.precipitacao,  
 d_clima.forca_vento_10m_max,  
 coalesce(f_pedidos.valor_pedido - f_pedidos.valor_frete, valor_pedido) as 'lucro',  
  
 case  
  when status_entrega in ('Entregue', 'Atrasado') and  
  data_real_entrega is not null and  
  datediff(day, data_pedido, data_real_entrega) >= 0  
  then datediff(day, data_pedido, data_real_entrega)  
  
 else null  
 end as 'dias_entrega',  
  
 case  
  when  
  datediff(day, data_pedido, data_real_entrega) < 0 then 1  
  else 0  
 end as 'flag_anomalia_data',  
  
 datediff(day, data_pedido, data_prevista_entrega) as 'SLA',

 case
    when precipitacao is null then 'sem dado'
    when precipitacao = 0 then 'sem chuva'
    when precipitacao <= 5 then 'chuva leve'
    when precipitacao <= 20 then 'chuva moderada'
    else 'chuva forte'
end as faixa_precipitacao,

case
    when forca_vento_10m_max is null then 'sem dado'
    when forca_vento_10m_max < 20 then 'fraco/normal'
    when forca_vento_10m_max < 40 then 'moderado'
    else 'forte'
end as faixa_vento,

case
    when temperatura_max is null then 'sem dado'
    when temperatura_max < 20 then 'ameno/frio'
    when temperatura_max <= 28 then 'normal'
    when temperatura_max <= 33 then 'quente'
    else 'calor extremo'
end as faixa_temperatura,

case
    when valor_pedido is null then 'sem dado'
    when valor_pedido < 100 then 'ate R$ 99'
    when valor_pedido <= 200 then 'R$ 100 a R$ 200'
    when valor_pedido <= 350 then 'R$ 201 a R$ 350'
    else 'acima de R$ 350'
end as faixa_valor_pedido,

case
    when datediff(day, f_pedidos.data_pedido, f_pedidos.data_prevista_entrega) is null then 'sem dado'
    when datediff(day, f_pedidos.data_pedido, f_pedidos.data_prevista_entrega) <= 3 then 'curta (2-3d)'
    when datediff(day, f_pedidos.data_pedido, f_pedidos.data_prevista_entrega) <= 5 then 'media (4-5d)'
    when datediff(day, f_pedidos.data_pedido, f_pedidos.data_prevista_entrega) <= 7 then 'longa (6-7d)'
    else 'critica (8d+)'
end as faixa_rota_sla,
  
case
    when datediff(day, f_pedidos.data_pedido, f_pedidos.data_prevista_entrega) is null then 99
    when datediff(day, f_pedidos.data_pedido, f_pedidos.data_prevista_entrega) <= 3 then 1
    when datediff(day, f_pedidos.data_pedido, f_pedidos.data_prevista_entrega) <= 5 then 2
    when datediff(day, f_pedidos.data_pedido, f_pedidos.data_prevista_entrega) <= 7 then 3
    else 4
end as ordem_faixa_rota_sla,

case
    when f_pedidos.data_real_entrega is not null
         and f_pedidos.data_prevista_entrega is not null
         and datediff(day, f_pedidos.data_pedido, f_pedidos.data_real_entrega) >= 0
         and datediff(day, f_pedidos.data_prevista_entrega, f_pedidos.data_real_entrega) >= 7
        then 'extravio (7d+)'
    when f_pedidos.data_real_entrega is not null
         and f_pedidos.data_prevista_entrega is not null
         and datediff(day, f_pedidos.data_pedido, f_pedidos.data_real_entrega) >= 0
         and datediff(day, f_pedidos.data_prevista_entrega, f_pedidos.data_real_entrega) >= 1
        then 'atraso padrao'
    else null
end as tipo_atraso



from  
 f_pedidos  
  
LEFT JOIN d_clima  
    ON f_pedidos.cidade = d_clima.cidade  
   AND f_pedidos.estado = d_clima.estado  
   AND f_pedidos.data_pedido = d_clima.data_clima